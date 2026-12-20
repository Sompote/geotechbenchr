#!/usr/bin/env python3
"""Write website/data.js from leaderboard/entries/*.json plus the community rows below.

    python3 website/build_data.py
"""
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = Path(__file__).resolve().parent
METHODS = ["pile_axial", "pile_group", "retaining_wall", "seepage",
           "shallow_bearing", "shallow_settlement", "slope_stability"]

# Rows reported by other users. Listed as reported, not re-graded.
COMMUNITY = [{
    "name": "Qwen4-35B-A3B (NVFP4)",
    "agent": "python",
    "condition": "--agent python, thinking, T 1.0, one sample",
    "max_tokens": "250,000",
    "kind": "score", "n": 338, "correct": 296, "pct": 87.6, "ci95": [83.6, 90.7],
    "by_method": {"pile_axial": [51, 62], "pile_group": [25, 36], "retaining_wall": [71, 77],
                  "seepage": [35, 41], "shallow_bearing": [40, 42],
                  "shallow_settlement": [35, 37], "slope_stability": [39, 43]},
    "source": "community", "contributor": "nextgenerationlabs",
    "issue": "https://github.com/Sompote/geotechbenchr/issues/1",
    "notes": ("Harness python agent (different protocol from direct and vote rows), NVFP4 weights. "
              "15 of 338 problems ran with a 32,000-token cap; two failed problems were re-run with "
              "the caps lifted and the passing attempt kept (up to +2 problems). run_python was not "
              "sandboxed and the code was not logged. No per-item file submitted."),
}]


def main():
    rows = []
    for p in sorted((ROOT / "leaderboard" / "entries").glob("*.json")):
        e = json.loads(p.read_text())
        if e.get("split") != "holdout_v1":
            continue
        vb = e.get("vs_baseline")
        rows.append({k: e.get(k) for k in ("name", "agent", "condition", "max_tokens", "kind", "n",
                                             "correct", "pct", "ci95", "by_method", "notes")}
                    | {"source": "paper" if str(e.get("source", "")).startswith("paper") else "maintainer", "vs": vb and {"gained": vb["gained"], "lost": vb["lost"],
                                                         "p": vb["mcnemar_p"]}})
    rows += COMMUNITY
    rows.sort(key=lambda r: (r["kind"] != "score", -r["pct"]))

    items = [json.loads(l) for l in (ROOT / "geotechbench" / "data" / "items.jsonl").open()]
    splits = json.loads((ROOT / "geotechbench" / "data" / "splits.json").read_text())
    hold = set(splits["holdout_v1"])
    per_method = Counter(i["method"] for i in items if i["problem_id"] in hold)
    data = {
        "rows": rows,
        "methods": METHODS,
        "holdout_by_method": {m: per_method[m] for m in METHODS},
        "n_items": len(items),
        "n_quantities": sum(len(i["answers"]) for i in items),
        "n_holdout": len(hold), "n_train": len(splits["train_v1"]),
    }
    (WEB / "data.js").write_text("window.GTB = " + json.dumps(data, ensure_ascii=False, indent=1) + ";\n")
    print(f"{len(rows)} rows, {data['n_items']} items, {data['n_quantities']} quantities -> data.js")


if __name__ == "__main__":
    main()
