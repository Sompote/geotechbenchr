#!/usr/bin/env python3
"""Add leaderboard rows from gtb run folders that are not part of the paper.

    python3 tools/import_runs.py            # writes leaderboard/entries + items, then run gtb leaderboard --write
    python3 tools/import_runs.py --runs DIR  # folder that holds the run folders named in RUNS

Each row comes from one complete holdout_v1 run (338 items, no errors). A vote run also gives a
pass@8 row (oracle), counted from the per-sample results it stores. tools/import_paper.py keeps
these entries, because it deletes only entries whose source is the paper.
"""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0, str(ROOT))
from geotechbench.dataset import METHODS  # noqa: E402
from geotechbench.grading import mcnemar, wilson  # noqa: E402
import geotechbench.leaderboard as lb  # noqa: E402

lb.LB = ROOT / "leaderboard"

SERVE = ("vLLM 0.36 nightly on one RTX 5090 (Vast), weights TechPrototyper/Qwen4-35B-A3B-NVFP4-W4A16-vllm, "
         "NVFP4 KV cache")
# key, run folder, name, condition, max tokens, baseline key, notes
RUNS = [
    ("Q4Greedy", "20261218T002436Z__direct__openai-qwen4", "Qwen4-35B-A3B (NVFP4)", "direct, greedy", "8,192", None,
     f"Thinking off. {SERVE}. A check with the official BF16 weights gave 162/338 against 163/338 "
     "(38 and 39 discordant problems, McNemar p = 1), so the 4-bit weights do not change the score."),
    ("Q4Vote", "20261218T011957Z__vote__openai-qwen4", "Qwen4-35B-A3B (NVFP4)", "majority vote of 8 samples", "8,192",
     "Q4Greedy", f"Self-consistency, no reference used to pick the answer; thinking off, T 0.6. {SERVE}."),
    ("Q4Think", "20261218T002928Z__direct__openai-qwen4", "Qwen4-35B-A3B (NVFP4)",
     "direct, thinking mode (reasoning effort high, T 1.0)", "32,768", "Q4Greedy",
     f"Thinking on, top-p 0.95, top-k 20, one sample. {SERVE}. 84 of 338 replies hit the 32,768-token cap "
     "before the answer block and score zero; 83.9 % of the answered problems are right."),
]
DATE = "2026-12-18"


def last_records(run: Path) -> dict:
    last = {}
    for line in open(run / "items.jsonl", encoding="utf-8"):
        r = json.loads(line)
        last[r["problem_id"]] = r
    return last


def by_method(recs: dict, passed: dict) -> dict:
    return {m: [sum(passed[p] for p in passed if recs[p]["method"] == m),
                sum(1 for p in passed if recs[p]["method"] == m)] for m in METHODS}


def entry(key, name, cond, tok, kind, recs, passed, cfg, notes, answered, base=None, P=None):
    k, n = sum(passed.values()), len(passed)
    lo, hi = wilson(k, n)
    e = {"name": name, "model": "Qwen/Qwen4-35B-A3B", "agent": cfg["agent"], "condition": f"{cond}, {tok} tok",
         "max_tokens": tok, "split": "holdout_v1", "kind": kind, "n": n, "correct": k, "pct": round(100 * k / n, 1),
         "ci95": [round(lo, 1), round(hi, 1)], "answered": answered, "by_method": by_method(recs, passed),
         "date": DATE, "protocol": {x: cfg.get(x) for x in ("temperature", "max_tokens", "n_samples", "extra_body")},
         "notes": notes, "source": "gtb run (maintainer)", "data_version": "0.4.1", "paper_key": key}
    if base:
        b = (P or {})[base]
        g = sum(passed[p] and not b[p] for p in passed)
        l = sum(b[p] and not passed[p] for p in passed)
        e["vs_baseline"] = {"baseline": base, "gained": g, "lost": l, "mcnemar_p": float(f"{mcnemar(g, l):.3g}")}
    lb.write_entry(e, passed)
    vs = f"  +{e['vs_baseline']['gained']}/-{e['vs_baseline']['lost']} p={e['vs_baseline']['mcnemar_p']}" if base else ""
    print(f"{name} | {cond} | {tok} | {k}/{n} = {e['pct']} % ({e['ci95'][0]}-{e['ci95'][1]}){vs}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runs", type=Path, default=ROOT.parent / "qwen4_vast" / "runs")
    a = ap.parse_args()
    hold = set(json.loads((ROOT / "geotechbench" / "data" / "splits.json").read_text())["holdout_v1"])
    P = {}
    for key, folder, name, cond, tok, base, notes in RUNS:
        run = a.runs / folder
        cfg = json.loads((run / "config.json").read_text())
        s = json.loads((run / "summary.json").read_text())
        recs = last_records(run)
        if set(recs) != hold or s["n_errors"] or any(r["status"] != "ok" for r in recs.values()):
            raise SystemExit(f"{folder}: not a complete holdout_v1 run")
        passed = {p: bool(r["pass"]) for p, r in recs.items()}
        if sum(passed.values()) != s["correct"]:
            raise SystemExit(f"{folder}: items.jsonl and summary.json disagree")
        P[key] = passed
        entry(key, name, cond, tok, "score", recs, passed, cfg, notes, s["answered"], base, P)
        if cfg["agent"] == "vote":
            anyp = {p: any(r["sample_pass"]) for p, r in recs.items()}
            entry(key + "Pass8", name, "pass@8 (any of 8 samples right)", tok, "oracle", recs, anyp, cfg,
                  "Upper bound, not a deployable score.", s["answered"])


if __name__ == "__main__":
    main()
