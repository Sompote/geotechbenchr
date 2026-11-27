"""Run a model over benchmark items, grade every answer and write a run folder.

A run folder (runs/<UTC time>__<agent>__<model>/) holds:
  config.json    everything needed to repeat the run
  items.jsonl    one record per item attempt (outputs, parsed answers, grades, timing)
  summary.json   the score with a Wilson 95 % interval, per-method results and statistics
Runs can be stopped and resumed with --resume; items that ended in an error are rerun.
"""
from __future__ import annotations

import json
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

from . import __version__
from .dataset import DEFAULT_VERSION, METHODS, VERSIONS, select, sha256
from .grading import grade, majority, parse_answers, wilson
from .prompts import SYSTEM_PROMPT, TOOL_NOTE, user_prompt
from .providers import RateLimited, make_provider
from .pytool import run_python

AGENTS = ("direct", "vote", "python")


def _slug(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "-", s).strip("-")


def solve(item: dict, provider, cfg: dict) -> dict:
    """Run one item with the configured agent and grade it."""
    user = user_prompt(item)
    t0 = time.time()
    rec = {"problem_id": item["problem_id"], "method": item["method"]}
    if cfg["agent"] == "direct":
        g = provider.generate(SYSTEM_PROMPT, user, temperature=cfg["temperature"],
                              max_tokens=cfg["max_tokens"], seed=cfg["seed"])
        ok, detail = grade(item, parse_answers(g.text))
        rec.update(output=g.text, stop=g.stop, served_model=g.served_model,
                   input_tokens=g.input_tokens, output_tokens=g.output_tokens, extra=g.extra)
    elif cfg["agent"] == "python":
        g = provider.generate_with_tools(SYSTEM_PROMPT + TOOL_NOTE, user,
                                         lambda code: run_python(code, cfg["tool_timeout"]),
                                         temperature=cfg["temperature"], max_tokens=cfg["max_tokens"],
                                         max_steps=cfg["max_steps"])
        ok, detail = grade(item, parse_answers(g.text))
        rec.update(output=g.text, stop=g.stop, served_model=g.served_model, tool_calls=g.tool_calls,
                   input_tokens=g.input_tokens, output_tokens=g.output_tokens, extra=g.extra)
    else:  # vote: n samples, majority answer, no reference used to pick
        gens = [provider.generate(SYSTEM_PROMPT, user, temperature=cfg["temperature"],
                                  max_tokens=cfg["max_tokens"],
                                  seed=None if cfg["seed"] is None else cfg["seed"] + k)
                for k in range(cfg["n_samples"])]
        sets = [parse_answers(g.text) for g in gens]
        voted, votes = majority(sets)
        ok, detail = grade(item, voted)
        rec.update(outputs=[g.text for g in gens], votes=votes, n_samples=len(gens),
                   sample_pass=[grade(item, s)[0] for s in sets],
                   served_model=gens[0].served_model if gens else "",
                   input_tokens=sum(g.input_tokens for g in gens),
                   output_tokens=sum(g.output_tokens for g in gens))
    rec.update(status="ok", pass_=ok, detail=detail, answered=any(d["given"] is not None for d in detail),
               secs=round(time.time() - t0, 1))
    rec["pass"] = rec.pop("pass_")
    return rec


def summarize(records: list[dict], cfg: dict) -> dict:
    last = {}
    for r in records:
        last[r["problem_id"]] = r
    rs = [r for r in last.values() if r.get("status") == "ok"]
    n, k = len(rs), sum(r["pass"] for r in rs)
    lo, hi = wilson(k, n)
    ans = [r for r in rs if r.get("answered")]
    s = {
        "harness_version": __version__, "data_version": cfg.get("data_version", DEFAULT_VERSION), "model": cfg["model"], "agent": cfg["agent"], "split": cfg["split"],
        "n_items": n, "n_errors": sum(1 for r in last.values() if r.get("status") != "ok"),
        "correct": k, "accuracy_pct": round(100 * k / n, 1) if n else 0.0, "ci95_pct": [round(lo, 1), round(hi, 1)],
        "answered": len(ans), "accuracy_when_answered_pct": round(100 * sum(r["pass"] for r in ans) / len(ans), 1) if ans else 0.0,
        "by_method": {m: [sum(r["pass"] for r in rs if r["method"] == m), sum(1 for r in rs if r["method"] == m)]
                      for m in METHODS if any(r["method"] == m for r in rs)},
        "tokens": {"input": sum(r.get("input_tokens", 0) for r in rs), "output": sum(r.get("output_tokens", 0) for r in rs)},
        "mean_secs_per_item": round(sum(r["secs"] for r in rs) / n, 1) if n else 0.0,
        "served_models": sorted({r.get("served_model", "") for r in rs if r.get("served_model")}),
    }
    if cfg["agent"] == "python":
        s["mean_tool_calls"] = round(sum(r.get("tool_calls", 0) for r in rs) / n, 2) if n else 0.0
    if cfg["agent"] == "vote":
        s["pass_at_n_pct"] = round(100 * sum(any(r["sample_pass"]) for r in rs) / n, 1) if n else 0.0
        s["first_sample_pct"] = round(100 * sum(r["sample_pass"][0] for r in rs if r["sample_pass"]) / n, 1) if n else 0.0
        strong = [r for r in rs if r["votes"] * 2 > r["n_samples"]]
        s["majority_agree"] = {"items": len(strong), "correct": sum(r["pass"] for r in strong)}
    return s


def run(cfg: dict) -> Path:
    if cfg["agent"] not in AGENTS:
        raise SystemExit(f"agent must be one of {AGENTS}")
    cfg.setdefault("data_version", DEFAULT_VERSION)
    if sha256(cfg["data_version"]) != VERSIONS[cfg["data_version"]][1]:
        print(f"warning: the bundled v{cfg['data_version']} items differ from the pinned release file")
    items = select(cfg["split"], cfg.get("methods"), cfg.get("ids"), cfg.get("limit", 0), cfg["data_version"])
    if cfg.get("resume"):
        out = Path(cfg["resume"])
        cfg = {"data_version": DEFAULT_VERSION, **json.loads((out / "config.json").read_text()),
               "n_concurrent": cfg["n_concurrent"]}
        items = select(cfg["split"], cfg.get("methods"), cfg.get("ids"), cfg.get("limit", 0), cfg["data_version"])
    else:
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        out = Path(cfg["out_dir"]) / f"{stamp}__{cfg['agent']}__{_slug(cfg['model'])}"
        out.mkdir(parents=True, exist_ok=True)
        (out / "config.json").write_text(json.dumps(cfg, indent=1))
    log = out / "items.jsonl"
    done = set()
    if log.exists():
        for line in open(log, encoding="utf-8"):
            r = json.loads(line)
            if r.get("status") == "ok":
                done.add(r["problem_id"])
    todo = [it for it in items if it["problem_id"] not in done]
    pkw = {k: cfg.get(k) for k in ("base_url", "api_key_env", "extra_body", "effort", "thinking",
                                   "fallbacks", "cc_use_api_key", "data_version") if cfg.get(k) is not None}
    provider = make_provider(cfg["model"], **pkw)
    if cfg["agent"] == "python" and not provider.supports_tools:
        raise SystemExit(f"{provider.name} does not support the python agent; use --agent direct or vote")
    print(f"{len(items)} items, {len(todo)} to run -> {out}", flush=True)

    lock, limit_hits, stop = threading.Lock(), [0], threading.Event()

    def task(it):
        if stop.is_set():
            return None
        try:
            return solve(it, provider, cfg)
        except RateLimited as e:
            return {"problem_id": it["problem_id"], "method": it["method"], "status": "rate_limited", "error": str(e)}
        except Exception as e:  # noqa: BLE001 - one bad item must not end the run
            return {"problem_id": it["problem_id"], "method": it["method"], "status": "error",
                    "error": f"{type(e).__name__}: {e}"[:500]}

    with ThreadPoolExecutor(max(1, cfg["n_concurrent"])) as ex:
        futs = [ex.submit(task, it) for it in todo]
        for i, f in enumerate(as_completed(futs), 1):
            r = f.result()
            if r is None:
                continue
            with lock, open(log, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")
            if r["status"] == "ok":
                limit_hits[0] = 0
                print(f"[{i}/{len(todo)}] {r['problem_id']:28s} {'PASS' if r['pass'] else 'fail'} {r['secs']}s", flush=True)
            else:
                print(f"[{i}/{len(todo)}] {r['problem_id']:28s} {r['status'].upper()} {r.get('error', '')[:100]}", flush=True)
                if r["status"] == "rate_limited":
                    limit_hits[0] += 1
                    if limit_hits[0] >= 5 and not stop.is_set():
                        stop.set()
                        print("usage limit reached 5 times in a row: stopping. Resume later with "
                              f"`gtb run --resume {out}`", flush=True)
    records = [json.loads(l) for l in open(log, encoding="utf-8")] if log.exists() else []
    s = summarize(records, cfg)
    (out / "summary.json").write_text(json.dumps(s, indent=1))
    print_summary(s)
    return out


def print_summary(s: dict) -> None:
    print(f"\n{s['model']}  agent={s['agent']}  split={s['split']}  data=v{s.get('data_version', '?')}")
    print(f"  correct {s['correct']}/{s['n_items']} = {s['accuracy_pct']} %  (95 % CI {s['ci95_pct'][0]}-{s['ci95_pct'][1]})"
          f"  errors {s['n_errors']}")
    print(f"  answered {s['answered']}, correct when answered {s['accuracy_when_answered_pct']} %")
    if "pass_at_n_pct" in s:
        print(f"  first sample {s['first_sample_pct']} %, any sample (pass@n) {s['pass_at_n_pct']} %, "
              f"majority agrees on {s['majority_agree']['items']} items ({s['majority_agree']['correct']} correct)")
    for m, (c, t) in s["by_method"].items():
        print(f"  {m:20s} {c:4d}/{t:<4d} {100 * c / t:5.1f} %")
