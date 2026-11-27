# Methodology

## Items and grading

The items are the 1,018 public problems of GeoTechBench v0.4.1, the release used by the paper
and the leaderboard. Each gives a statement, often
with the method, equations and office rules written into it, and one or more named quantities
with a unit and a tolerance. A number passes when |given − reference| ≤ |reference| × τ / 100;
verdicts must match exactly after normalisation; an item is correct only when every quantity
passes. The upstream files also mark items as `eval` (220) or `test` (798), which this harness
exposes as splits of the same names.

## The `holdout_v1` / `train_v1` split

Many items are parametric variants of one template, or several questions about one worked
example in a source manual, so a random item split would put near-copies on both sides. The
split groups items by their `cluster_id` (template family or source example), or by family plus
template for older items, and assigns whole groups to the holdout per method until 30 % of each
method's items are reached (seed 0). The result is 680 training and 338 holdout items with no
group on both sides, so the holdout measures transfer to unseen templates and sources.

| Method | train_v1 | holdout_v1 |
|---|---:|---:|
| Pile axial capacity | 117 | 62 |
| Pile group | 63 | 36 |
| Retaining wall | 156 | 77 |
| Seepage | 81 | 41 |
| Shallow bearing capacity | 92 | 42 |
| Shallow settlement | 77 | 37 |
| Slope stability | 94 | 43 |

## How the leaderboard rows were produced

All rows use release v0.4.1 on the 338 `holdout_v1` problems, the prompts in
`geotechbench/prompts.py` and the grading in `geotechbench/grading.py`. Open models were served
with vLLM in non-thinking mode unless stated, with greedy decoding for `direct` rows and
T 0.6, top-p 0.95, top-k 20 for sampled rows. `tools/import_paper.py` rebuilds every row from the
paper's result files with the scoring rules below.

| Row | Protocol |
|---|---|
| TellusHive agent (Claude Opus 5.5, GPT-6.1-terra, GPT-6.2-sol) | one TellusHive agent per problem, driven by Claude Code or the Codex CLI, with calculation tools over MCP (calc_sheet, run_python, design modules, standards search). The Claude row reran the 81 problems reworded in v0.4.1 and re-grades its earlier answers on the 257 unchanged problems with the v0.4.1 keys |
| DeepSeek-V4.1-Flash | `gtb run --agent direct` through OpenRouter, default reasoning, 32,000 tokens, no tools |
| Qwen3.8-27B | A100 80 GB, bf16 |
| Qwen3.5-9B, Gemma-4-12B-it | RTX 5090; Qwen in bf16, Gemma with FP8 weights, text only |
| direct, greedy | one greedy answer, 8,192 new tokens (6,144 where stated) |
| direct, thinking mode | thinking on, ≤ 14,336 tokens, the first of the sampled answers |
| majority vote of 8 | 8 samples ≤ 8,192 tokens (14,336 with thinking); the answer set shared by most samples, two sets agreeing when every quantity is within 1 %; no reference used to pick |
| pass@8 (oracle) | a problem counts if any of the same 8 samples is right; an upper bound, not a deployable score |
| + SFT | QLoRA r 32 on 1,155 Claude Opus 5.5 solutions to `train_v1` problems that passed every graded quantity; lr 1e-4, 3 epochs |
| + RFT | QLoRA on the model's own correct `train_v1` solutions (4 samples per problem, T 0.6, shortest correct kept, ≤ 2 per problem); lr 5e-5, 3 epochs |
| + GRPO | Dr. GRPO pilot, no KL, groups of 8, 50 steps, lr 5e-6, LoRA r 32 on a 4-bit base, reward 1 / 0.5 × fraction passed / 0, completions ≤ 4,096 tokens |
| + distillation | QLoRA on DeepSeek-V4.1-Flash reasoning traces for `train_v1` (668 examples of ≤ 13,000 tokens), evaluated in thinking mode |

The **vs baseline** column pairs each row with the same model without fine-tuning at the same
budget, or with greedy decoding for a vote row, and reports the problems gained and lost with the
exact McNemar p-value. Each trained row comes from one training seed, so differences of a few
points are within run-to-run variation.
