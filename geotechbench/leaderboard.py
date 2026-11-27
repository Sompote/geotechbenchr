"""Leaderboard entries, per-item result files and paired comparisons.

leaderboard/entries/<slug>.json   one scored condition (model + agent + protocol)
leaderboard/items/<slug>.csv      problem_id,pass for that condition (enables paired tests)
LEADERBOARD.md                    generated table (`gtb leaderboard --write`)
"""
from __future__ import annotations

import csv
import json
import re
from datetime import date
from pathlib import Path

from .dataset import METHODS
from .grading import mcnemar, wilson

ROOT = Path.cwd()
LB = ROOT / "leaderboard"
SHORT = {"pile_axial": "Pile ax.", "pile_group": "Pile grp", "retaining_wall": "Ret. wall", "seepage": "Seepage",
         "shallow_bearing": "Bearing", "shallow_settlement": "Settle.", "slope_stability": "Slope"}


def slugify(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def write_entry(entry: dict, item_pass: dict[str, bool]) -> Path:
    (LB / "entries").mkdir(parents=True, exist_ok=True)
    (LB / "items").mkdir(parents=True, exist_ok=True)
    slug = entry.get("slug") or slugify(f"{entry['name']} {entry.get('condition') or entry['agent']}")
    entry = {**entry, "slug": slug}
    p = LB / "entries" / f"{slug}.json"
    p.write_text(json.dumps(entry, indent=1))
    with open(LB / "items" / f"{slug}.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["problem_id", "pass"])
        for pid in sorted(item_pass):
            w.writerow([pid, int(item_pass[pid])])
    return p


def entry_from_run(run_dir: Path, name: str, notes: str = "", kind: str = "score") -> Path:
    s = json.loads((run_dir / "summary.json").read_text())
    cfg = json.loads((run_dir / "config.json").read_text())
    last = {}
    for line in open(run_dir / "items.jsonl", encoding="utf-8"):
        r = json.loads(line)
        last[r["problem_id"]] = r
    item_pass = {pid: bool(r.get("pass")) for pid, r in last.items() if r.get("status") == "ok"}
    entry = {"name": name, "model": s["model"], "agent": s["agent"], "split": s["split"], "kind": kind,
             "data_version": s.get("data_version", "0.4.1"),
             "n": s["n_items"], "correct": s["correct"], "pct": s["accuracy_pct"], "ci95": s["ci95_pct"],
             "answered": s["answered"], "by_method": s["by_method"], "date": str(date.today()),
             "protocol": {k: cfg.get(k) for k in ("temperature", "max_tokens", "n_samples", "effort", "thinking", "extra_body")},
             "notes": notes, "source": "gtb run"}
    return write_entry(entry, item_pass)


def load_entries(split: str | None = None) -> list[dict]:
    out = []
    for p in sorted((LB / "entries").glob("*.json")):
        e = json.loads(p.read_text())
        if split is None or e["split"] == split:
            out.append(e)
    return sorted(out, key=lambda e: (e["kind"] != "score", -e["pct"]))


def load_items(slug_or_run: str) -> dict[str, bool]:
    p = Path(slug_or_run)
    if (p / "items.jsonl").exists():
        last = {}
        for line in open(p / "items.jsonl", encoding="utf-8"):
            r = json.loads(line)
            last[r["problem_id"]] = r
        return {k: bool(r.get("pass")) for k, r in last.items() if r.get("status") == "ok"}
    csvp = LB / "items" / f"{slug_or_run}.csv"
    if not csvp.exists():
        raise SystemExit(f"no run folder or leaderboard entry called '{slug_or_run}'")
    with open(csvp) as f:
        return {r["problem_id"]: r["pass"] == "1" for r in csv.DictReader(f)}


def compare(a: str, b: str) -> str:
    A, B = load_items(a), load_items(b)
    common = sorted(set(A) & set(B))
    if not common:
        raise SystemExit("the two results share no items")
    ka, kb = sum(A[p] for p in common), sum(B[p] for p in common)
    only_a = sum(1 for p in common if A[p] and not B[p])
    only_b = sum(1 for p in common if B[p] and not A[p])
    n = len(common)
    lines = [f"paired comparison on {n} common items",
             f"  A {a}: {ka}/{n} = {100 * ka / n:.1f} %  (95 % CI {wilson(ka, n)[0]:.1f}-{wilson(ka, n)[1]:.1f})",
             f"  B {b}: {kb}/{n} = {100 * kb / n:.1f} %  (95 % CI {wilson(kb, n)[0]:.1f}-{wilson(kb, n)[1]:.1f})",
             f"  only A correct {only_a}, only B correct {only_b}, exact McNemar p = {mcnemar(only_a, only_b):.3g}"]
    return "\n".join(lines)


def _vs(e: dict) -> str:
    v = e.get("vs_baseline")
    if not v:
        return "–"
    p = v["mcnemar_p"]
    ps = "< 0.001" if p < 0.001 else f"{p:.3f}" if p < 0.01 else f"{p:.2f}"
    return f"+{v['gained']} / −{v['lost']} (p {ps})"


def render(entries: list[dict], split: str) -> str:
    head = ["| # | Model | Condition | Max tokens | Correct | Accuracy, % (95 % CI) | vs baseline† | "
            + " | ".join(SHORT[m] for m in METHODS) + " |",
            "|---:|---|---|---:|---:|---|---|" + "---:|" * len(METHODS)]
    rows, k = [], 0
    for e in entries:
        k += e["kind"] == "score"
        rank = str(k) if e["kind"] == "score" else "–"
        cells = []
        for m in METHODS:
            c, t = e["by_method"].get(m, [0, 0])
            cells.append(f"{100 * c / t:.0f}" if t >= 5 else "–")  # too few items to show
        acc = f"**{e['pct']:.1f}** ({e['ci95'][0]:.1f}–{e['ci95'][1]:.1f})"
        cond = e.get("condition") or e["agent"]
        tok = e.get("max_tokens", "–")
        cond = cond.replace(f", {tok} tok", "")
        if e["kind"] != "score":
            cond += f" *({e['kind']})*"
        rows.append(f"| {rank} | {e['name']} | {cond} | {tok} | {e['correct']}/{e['n']} | {acc} | {_vs(e)} | "
                    + " | ".join(cells) + " |")
    return "\n".join(head + rows)


def build_markdown(split: str = "holdout_v1") -> str:
    entries = load_entries(split)
    base = {e.get("paper_key"): e for e in entries if e.get("paper_key")}
    notes = []
    for e in entries:
        if e.get("notes"):
            b = base.get((e.get("vs_baseline") or {}).get("baseline"))
            ref = f" Baseline: {b['name']}, {b['condition']}." if b else ""
            notes.append(f"- **{e['name']}** ({e.get('condition') or e['agent']}): {e['notes']}{ref}")
    return "\n".join([
        "# GeoTechBench leaderboard",
        "",
        f"Release v0.4.1, split `{split}` ({entries[0]['n'] if entries else 0} problems). Accuracy is the share of "
        "problems with **every** graded quantity inside its tolerance, and the method columns give the accuracy in % "
        "for each method. Rows marked *(oracle)* count a problem when any of 8 samples is right, so they are upper "
        "bounds and not deployable scores. Compare open-model rows only at the same output budget (Max tokens). "
        "Generated by `gtb leaderboard --write`.",
        "",
        "† **vs baseline**: problems the row solves that its baseline does not (+) and the reverse (−), with the "
        "exact McNemar p-value. The baseline of each row is named in the notes: the same model without fine-tuning, "
        "or greedy decoding for a vote row.",
        "",
        render(entries, split),
        "",
        "## Notes",
        "",
        *notes,
        "",
    ])
