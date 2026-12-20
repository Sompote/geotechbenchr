"""Build the leaderboard from the result files of the paper (release 0.4.1, holdout_v1, 338 problems).

    python tools/import_paper.py --results ../results --ds-run ../git/runs/<DeepSeek run folder>
    python tools/import_paper.py --check            # also compare every row with the paper's Table 7

Every row is scored exactly as in the paper's build script:
  single  first record per problem (a greedy answer, the first thinking-mode sample, or an agent run)
  vote    majority answer of the samples, chosen without the reference, then graded with the 0.4.1 keys
  oracle  pass@8: a problem counts if any sample is right (an upper bound, not a deployable score)
Records whose status is not "ok" are skipped. The Claude agent row combines the 81 reworded problems,
rerun on 0.4.1, with the release 0.4 answers on the 257 unchanged problems re-graded with the 0.4.1 keys.
The raw result files (about 300 MB of model output) are not part of this repository; the leaderboard
keeps one pass/fail per problem per row, which is enough for paired comparisons.
"""
import argparse
import collections
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from geotechbench.dataset import METHODS, load_items, select, unchanged_since_v04  # noqa: E402
from geotechbench.grading import grade, majority, mcnemar, wilson  # noqa: E402
from geotechbench.leaderboard import LB, write_entry  # noqa: E402

ITEMS = {it["problem_id"]: it for it in load_items("0.4.1")}
HOLD = {it["problem_id"] for it in select("holdout_v1")}
UNCH = unchanged_since_v04("0.4.1")
PROTO = ("Fixed system and user prompt (geotechbench/prompts.py); open models served with vLLM, "
         "non-thinking mode unless stated, T 0.6, top-p 0.95, top-k 20 for sampled conditions.")
Q9, Q27, G12 = "Qwen3.5-9B", "Qwen3.8-27B", "Gemma-4-12B-it"
M9, M27, MG = "Qwen/Qwen3.5-9B", "Qwen/Qwen3.8-27B", "google/gemma-4-12B-it"

# key, name, model, agent, condition, tokens, results file, mode, baseline key, kind, notes, paper (correct)
ROWS = [
    ("ClaudeAgent", "Claude Opus 5.5", "anthropic/claude-opus-5-5 via Claude Code", "tellushive",
     "TellusHive agent + calculation tools (Claude Code)", "CLI", "hive_claude_v041_holdout.jsonl", "claude", None, "score",
     "Single TellusHive agent; Claude Code runs as the model with TellusHive tools over MCP (calc_sheet, run_python, "
     "design modules, standards search). 81 reworded problems rerun on 0.4.1; 257 unchanged problems keep the "
     "release 0.4 answers re-graded with the 0.4.1 keys.", 338),
    ("CodexAgent", "GPT-6.1-terra", "openai/gpt-6.1-terra via Codex CLI", "tellushive",
     "TellusHive agent + calculation tools (Codex)", "CLI", "hive_codex_v041_holdout.jsonl", "single", None, "score",
     "Single TellusHive agent; Codex CLI (reasoning effort medium) with TellusHive tools over MCP.", 324),
    ("CodexSol", "GPT-6.2-sol", "openai/gpt-6.2-sol via Codex CLI", "tellushive",
     "TellusHive agent + calculation tools (Codex)", "CLI", "hive_sol62_v041_holdout.jsonl", "single", "CodexAgent", "score",
     "Single TellusHive agent; Codex CLI with TellusHive tools over MCP.", 335),
    ("DSFlash", "DeepSeek-V4.1-Flash", "deepseek/deepseek-v4.1-flash-1017 via OpenRouter", "direct",
     "direct, API, default reasoning", "32,000", "DS_RUN", "single", None, "score",
     "OpenRouter, no tools; run with this harness (gtb run).", 280),

    ("QBigVote", Q27, M27, "vote", "majority vote of 8 samples", "8,192", "sample_base27_bo8_v041_holdout.jsonl", "vote", "QBig", "score",
     "Self-consistency, no reference used to pick the answer. A100 80 GB, bf16.", 245),
    ("QBig", Q27, M27, "direct", "direct, greedy", "8,192", "eval_base27_v041_holdout.jsonl", "single", None, "score",
     "No fine-tuning. A100 80 GB, bf16.", 206),
    ("QBigRft", f"{Q27} + RFT", f"{M27} + LoRA", "direct", "direct, greedy", "8,192", "eval_rft27_v041_holdout.jsonl", "single", "QBig", "score",
     "QLoRA on the model's own correct train-split solutions (rejection-sampling fine-tuning).", 195),
    ("QBigGrpoVote", f"{Q27} + GRPO", f"{M27} + LoRA", "vote", "majority vote of 8 samples", "8,192", "sample_grpo27_bo8_v041_holdout.jsonl", "vote", "QBigVote", "score",
     "GRPO pilot, 50 steps, tolerance reward.", 243),
    ("QBigGrpo", f"{Q27} + GRPO", f"{M27} + LoRA", "direct", "direct, greedy", "8,192", "eval_grpo27_v041_holdout.jsonl", "single", "QBig", "score",
     "GRPO pilot, 50 steps, tolerance reward.", 199),
    ("QBigSft", f"{Q27} + SFT", f"{M27} + LoRA", "direct", "direct, greedy", "8,192", "eval_sft27_v041_holdout.jsonl", "single", "QBig", "score",
     "QLoRA on verified Claude Opus 5.5 solutions (answer-first summaries).", 70),

    ("QVote", Q9, M9, "vote", "majority vote of 8 samples", "8,192", "sample_base_bo8_v041_holdout.jsonl", "vote", "QBase", "score",
     "Self-consistency, no reference used to pick the answer. RTX 5090.", 186),
    ("QGrpoVote", f"{Q9} + GRPO", f"{M9} + LoRA", "vote", "majority vote of 8 samples", "8,192", "sample_grpo_bo8_v041_holdout.jsonl", "vote", "QVote", "score",
     "GRPO pilot, 50 steps, tolerance reward.", 188),
    ("QDistVote", f"{Q9} + distillation", f"{M9} + LoRA", "vote", "majority vote of 8 samples, thinking mode", "14,336", "sample_ds41_think8_v041_holdout.jsonl", "vote", "QVote", "score",
     "QLoRA on DeepSeek-V4.1-Flash reasoning traces (668 examples); thinking mode.", 159),
    ("QThink", Q9, M9, "direct", "direct, thinking mode (first sample, T 0.6)", "14,336", "sample_base_think_v041_holdout.jsonl", "single", "QBase", "score",
     "Thinking mode on.", 159),
    ("QDist", f"{Q9} + distillation", f"{M9} + LoRA", "direct", "direct, thinking mode (first sample, T 0.6)", "14,336", "sample_ds41_think8_v041_holdout.jsonl", "single", "QThink", "score",
     "QLoRA on DeepSeek-V4.1-Flash reasoning traces; 68 % of samples reach the token limit.", 93),
    ("QBase", Q9, M9, "direct", "direct, greedy", "8,192", "eval_base8k_v041_holdout.jsonl", "single", None, "score",
     "Reference row for the 9B fine-tuning comparisons.", 150),
    ("QGrpo", f"{Q9} + GRPO", f"{M9} + LoRA", "direct", "direct, greedy", "8,192", "eval_grpo8k_v041_holdout.jsonl", "single", "QBase", "score",
     "GRPO pilot, 50 steps, tolerance reward.", 146),
    ("QRft", f"{Q9} + RFT", f"{M9} + LoRA", "direct", "direct, greedy", "8,192", "eval_rft8k_v041_holdout.jsonl", "single", "QBase", "score",
     "QLoRA on the model's own correct train-split solutions (rejection-sampling fine-tuning).", 143),
    ("QBaseSix", Q9, M9, "direct", "direct, greedy", "6,144", "eval_base_v041_holdout.jsonl", "single", None, "score",
     "Shorter output budget; reference row for the 9B SFT row.", 141),
    ("QSft", f"{Q9} + SFT", f"{M9} + LoRA", "direct", "direct, greedy", "6,144", "eval_ft_v041_holdout.jsonl", "single", "QBaseSix", "score",
     "QLoRA on 1,155 verified Claude Opus 5.5 solutions (answer-first summaries).", 42),

    ("GVote", G12, MG, "vote", "majority vote of 8 samples", "8,192", "sample_gemma12_bo8_v041_holdout.jsonl", "vote", "GBase", "score",
     "FP8 weights, text only, RTX 5090.", 146),
    ("GBase", G12, MG, "direct", "direct, greedy", "8,192", "eval_gemma12_8k_v041_holdout.jsonl", "single", None, "score",
     "FP8 weights, text only, RTX 5090.", 117),

    ("QBigOracle", Q27, M27, "vote", "pass@8 (any of 8 samples right)", "8,192", "sample_base27_bo8_v041_holdout.jsonl", "oracle", None, "oracle",
     "Upper bound, not a deployable score.", None),
    ("QOracle", Q9, M9, "vote", "pass@8 (any of 8 samples right)", "8,192", "sample_base_bo8_v041_holdout.jsonl", "oracle", None, "oracle",
     "Upper bound, not a deployable score.", None),
    ("GOracle", G12, MG, "vote", "pass@8 (any of 8 samples right)", "8,192", "sample_gemma12_bo8_v041_holdout.jsonl", "oracle", None, "oracle",
     "Upper bound, not a deployable score.", None),
]


def answers(rec):
    a = {d["name"]: d["given"] for d in rec["detail"]}
    return None if all(v is None for v in a.values()) else a


def records(path):
    smp = collections.defaultdict(list)
    for line in open(path, encoding="utf-8"):
        x = json.loads(line)
        if x.get("status", "ok") == "ok" and x["problem_id"] in HOLD:
            smp[x["problem_id"]].append(x)
    return smp


def score(path, mode):
    """Return (pass map, number of problems with a parsed answer)."""
    smp = records(path)
    if mode == "single":
        return {p: bool(v[0]["pass"]) for p, v in smp.items()}, sum(answers(v[0]) is not None for v in smp.values())
    if mode == "oracle":
        return {p: any(x["pass"] for x in v) for p, v in smp.items()}, len(smp)
    pm, n_ans = {}, 0
    for p, v in smp.items():
        voted, _ = majority([answers(x) for x in v])
        pm[p] = voted is not None and grade(ITEMS[p], voted)[0]
        n_ans += voted is not None
    return pm, n_ans


def claude_combined(results):
    new, _ = score(results / "hive_claude_v041_holdout.jsonl", "single")
    new = {p: v for p, v in new.items() if p not in UNCH}
    old = {}
    for line in open(results / "hive_claude_holdout.jsonl", encoding="utf-8"):
        x = json.loads(line)
        if x["status"] in ("ok", "timeout"):
            old[x["problem_id"]] = x
    regr = {p: bool(grade(ITEMS[p], {d["name"]: d["given"] for d in old[p]["detail"]})[0]) for p in HOLD & UNCH}
    pm = {**regr, **new}
    return pm, len(pm)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--results", type=Path, default=ROOT.parent / "results")
    ap.add_argument("--ds-run", type=Path, default=ROOT.parent / "git" / "runs" /
                    "20261118T043953Z__direct__openai-deepseek-deepseek-v4.1-flash-1017")
    ap.add_argument("--check", action="store_true", help="fail unless every row matches the paper's Table 7")
    args = ap.parse_args()

    for p in (LB / "entries").glob("*.json"):  # paper rows only; rows from tools/import_runs.py stay
        if json.loads(p.read_text()).get("source", "").startswith("paper"):
            (LB / "items" / f"{p.stem}.csv").unlink(missing_ok=True)
            p.unlink()
    P, ANS, bad = {}, {}, []
    for key, name, model, agent, cond, tok, fn, mode, base, kind, notes, paper in ROWS:
        if mode == "claude":
            pm, n_ans = claude_combined(args.results)
        else:
            path = args.ds_run / "items.jsonl" if fn == "DS_RUN" else args.results / fn
            pm, n_ans = score(path, mode)
        if set(pm) != HOLD:
            raise SystemExit(f"{key}: {len(pm)} of {len(HOLD)} holdout problems in {fn}")
        P[key], ANS[key] = pm, n_ans
    for key, name, model, agent, cond, tok, fn, mode, base, kind, notes, paper in ROWS:
        pm, n_ans = P[key], ANS[key]
        k, n = sum(pm.values()), len(pm)
        lo, hi = wilson(k, n)
        e = {"name": name, "model": model, "agent": agent, "condition": f"{cond}, {tok} tok" if tok != "CLI" else cond,
             "max_tokens": tok, "split": "holdout_v1", "kind": kind, "n": n, "correct": k, "pct": round(100 * k / n, 1),
             "ci95": [round(lo, 1), round(hi, 1)], "answered": n_ans,
             "by_method": {m: [sum(v for p, v in pm.items() if ITEMS[p]["method"] == m),
                               sum(1 for p in pm if ITEMS[p]["method"] == m)] for m in METHODS},
             "unchanged_pct": round(100 * sum(pm[p] for p in pm if p in UNCH) / len(UNCH & set(pm)), 1),
             "reworded_pct": round(100 * sum(pm[p] for p in pm if p not in UNCH) / len(set(pm) - UNCH), 1),
             "date": "2026-11-19", "protocol": PROTO, "notes": notes, "source": "paper (Table 7)",
             "data_version": "0.4.1", "paper_key": key}
        if base:
            bm = P[base]
            g = sum(pm[p] and not bm[p] for p in pm)
            l = sum(bm[p] and not pm[p] for p in pm)
            e["vs_baseline"] = {"baseline": base, "gained": g, "lost": l, "mcnemar_p": float(f"{mcnemar(g, l):.3g}")}
        write_entry(e, pm)
        flag = "" if paper is None or paper == k else f"   <-- paper says {paper}"
        if flag:
            bad.append(key)
        vs = f"  +{e['vs_baseline']['gained']}/-{e['vs_baseline']['lost']} p={e['vs_baseline']['mcnemar_p']}" if base else ""
        print(f"{name:26s} {cond[:44]:44s} {tok:>7s} {k:3d}/{n} {e['pct']:5.1f}{vs}{flag}")
    if args.check and bad:
        raise SystemExit(f"rows that differ from the paper: {bad}")


if __name__ == "__main__":
    main()
