# GeoTechBench

**A benchmark of graded geotechnical design calculations for language models, with a
runnable evaluation harness and a leaderboard.**

GeoTechBench asks a model to solve real design problems in seven areas (pile axial capacity,
pile groups, retaining walls, seepage, shallow bearing capacity, settlement and slope
stability) and grades every reported number against a reference value within a stated
tolerance, so a score means "the engineering answer was right", not "the text looked
plausible". This repository packages the public tier (1,018 problems, 2,227 graded
quantities) of release v0.4.1, the release used in the accompanying paper, and a Python
harness in the spirit of Terminal-Bench: one command runs any model,
through an API, a local server or Claude Code on your own computer, and writes a run folder
you can score, compare and submit to the leaderboard. Nothing needs Docker, although a Docker
image is provided for running untrusted model code.

| | |
|---|---|
| Problems | 1,018 (public tier of GeoTechBench v0.4.1), 2,227 graded quantities |
| Leaderboard | 22 conditions from the paper (4 frontier systems, 3 open models with voting and fine-tuning), 3 later Qwen4-35B-A3B runs and 1 community row, all on the 338 holdout problems |
| Default test set | `holdout_v1`: 338 problems from templates and sources kept out of `train_v1` (680) |
| Grading | each quantity within its tolerance (mostly 0.5–2 %); verdicts exact; an item counts only if **all** pass |
| Providers | Anthropic API, any OpenAI-compatible server (OpenAI, vLLM, OpenRouter, DeepSeek, Ollama), Claude Code CLI, offline dummies |
| Agents | `direct` (one answer), `vote` (majority of N samples), `python` (tool loop with a Python interpreter) |
| Requirements | Python ≥ 3.9; no dependencies for the core; `anthropic` / `openai` SDKs as optional extras |

## Leaderboard (release v0.4.1, holdout_v1, 338 problems)

Every row covers all 338 holdout problems of release v0.4.1. The rows marked *paper* are the
results of the accompanying paper, *Small language models for geotechnical design calculations: a
benchmark study of fine-tuning, majority voting and hybrid routing*, and `tools/import_paper.py --check`
rebuilds them from the paper's result files and fails unless each count matches the paper's table.
Rows marked *maintainer run* are later `gtb run` results by the benchmark maintainer, added with
`tools/import_runs.py`, and like the paper rows they have per-problem results in the repository.
Rows contributed by other users name the contributor's GitHub account in the Source column, and
they are listed as reported until a per-item result file is submitted.

| # | Model | Condition | Max tokens | Correct | Accuracy, % (95 % CI) | vs baseline | Source |
|---:|---|---|---:|---:|---|---|---|
| 1 | Claude Opus 5.5 | TellusHive agent + calculation tools (Claude Code) | CLI | 338/338 | **100.0** (98.9–100.0) | – | paper |
| 2 | GPT-6.2-sol | TellusHive agent + calculation tools (Codex) | CLI | 335/338 | **99.1** (97.4–99.7) | +11 / −0 vs GPT-6.1-terra | paper |
| 3 | GPT-6.1-terra | TellusHive agent + calculation tools (Codex) | CLI | 324/338 | **95.9** (93.2–97.5) | – | paper |
| 4 | Qwen4-35B-A3B (NVFP4) | `--agent python`, thinking, T 1.0, one sample | 250,000‡ | 296/338 | **87.6** (83.6–90.7) | –§ | [@nextgenerationlabs](https://github.com/nextgenerationlabs) ([#1](https://github.com/Sompote/geotechbenchr/issues/1)) |
| 5 | DeepSeek-V4.1-Flash | direct, API, default reasoning | 32,000 | 280/338 | **82.8** (78.5–86.5) | – | paper |
| 6 | Qwen3.8-27B | majority vote of 8 samples | 8,192 | 245/338 | **72.5** (67.5–77.0) | +46 / −7 vs greedy (p < 0.001) | paper |
| 7 | Qwen3.8-27B + GRPO | majority vote of 8 samples | 8,192 | 243/338 | **71.9** (66.9–76.4) | +13 / −15 vs base vote (p 0.85) | paper |
| 8 | Qwen4-35B-A3B (NVFP4) | direct, thinking mode (effort high, T 1.0) | 32,768 | 213/338 | **63.0** (57.8–68.0) | +78 / −28 vs greedy (p < 0.001) | maintainer run |
| 9 | Qwen3.8-27B | direct, greedy | 8,192 | 206/338 | **60.9** (55.7–66.0) | – | paper |
| 10 | Qwen3.8-27B + GRPO | direct, greedy | 8,192 | 199/338 | **58.9** (53.6–64.0) | +18 / −25 (p 0.36) | paper |
| 11 | Qwen4-35B-A3B (NVFP4) | majority vote of 8 samples | 8,192 | 199/338 | **58.9** (53.6–64.0) | +57 / −21 vs greedy (p < 0.001) | maintainer run |
| 12 | Qwen3.8-27B + RFT | direct, greedy | 8,192 | 195/338 | **57.7** (52.4–62.8) | +22 / −33 (p 0.18) | paper |
| 13 | Qwen3.5-9B + GRPO | majority vote of 8 samples | 8,192 | 188/338 | **55.6** (50.3–60.8) | +26 / −24 vs base vote (p 0.89) | paper |
| 14 | Qwen3.5-9B | majority vote of 8 samples | 8,192 | 186/338 | **55.0** (49.7–60.2) | +44 / −8 vs greedy (p < 0.001) | paper |
| 15 | Qwen4-35B-A3B (NVFP4) | direct, greedy | 8,192 | 163/338 | **48.2** (42.9–53.5) | – | maintainer run |
| 16 | Qwen3.5-9B | direct, thinking mode | 14,336 | 159/338 | **47.0** (41.8–52.4) | +41 / −32 vs greedy (p 0.35) | paper |
| 17 | Qwen3.5-9B + distillation | majority vote of 8, thinking mode | 14,336 | 159/338 | **47.0** (41.8–52.4) | +23 / −50 vs base vote (p 0.002) | paper |
| 18 | Qwen3.5-9B | direct, greedy | 8,192 | 150/338 | **44.4** (39.2–49.7) | – | paper |
| 19 | Gemma-4-12B-it | majority vote of 8 samples | 8,192 | 146/338 | **43.2** (38.0–48.5) | +43 / −14 vs greedy (p < 0.001) | paper |
| 20 | Qwen3.5-9B + GRPO | direct, greedy | 8,192 | 146/338 | **43.2** (38.0–48.5) | +28 / −32 (p 0.70) | paper |
| 21 | Qwen3.5-9B + RFT | direct, greedy | 8,192 | 143/338 | **42.3** (37.2–47.6) | +35 / −42 (p 0.49) | paper |
| 22 | Qwen3.5-9B | direct, greedy | 6,144 | 141/338 | **41.7** (36.6–47.0) | – | paper |
| 23 | Gemma-4-12B-it | direct, greedy | 8,192 | 117/338 | **34.6** (29.7–39.8) | – | paper |
| 24 | Qwen3.5-9B + distillation | direct, thinking mode | 14,336 | 93/338 | **27.5** (23.0–32.5) | +15 / −81 vs base thinking (p < 0.001) | paper |
| 25 | Qwen3.8-27B + SFT | direct, greedy | 8,192 | 70/338 | **20.7** (16.7–25.3) | +8 / −144 (p < 0.001) | paper |
| 26 | Qwen3.5-9B + SFT | direct, greedy | 6,144 | 42/338 | **12.4** (9.3–16.4) | +5 / −104 vs 6,144-token base (p < 0.001) | paper |

**vs baseline** counts the problems a row solves that its baseline does not (+) and the reverse
(−), with the exact McNemar p-value. Unless stated, the baseline is the same model, greedy, at the
same output budget. Two results lead the table. Majority voting over 8 samples, which picks an
answer without using the reference, raises every open model (+11.6 points for the 27B, +10.7 for
Qwen4-35B-A3B, +10.6 for the 9B and +8.6 for Gemma, all p < 0.001). In contrast, no fine-tuning method (RFT, GRPO, SFT on
Claude Opus solutions, distillation of DeepSeek reasoning) gives a significant gain at either model
size, and supervised fine-tuning on short, answer-first solutions makes both models much worse.
The pass@8 upper bound, where a problem counts when any of the 8 samples is right, is 80.8 % for
the 27B, 75.4 % for Qwen4-35B-A3B, 65.4 % for the 9B and 58.6 % for Gemma, so a better way of
choosing among samples still has room to gain. Qwen4-35B-A3B, a mixture-of-experts model with
about 3B active parameters, trails the dense Qwen3.8-27B under both matched protocols (greedy 22
against 65 problems, vote 23 against 69, both p < 0.001), whereas thinking mode lifts it by 14.8
points over its greedy score (+78 / −28, p < 0.001) even though 84 of its 338 replies hit the
32,768-token cap. Its rows use 4-bit NVFP4 weights, and a greedy check with the official BF16
weights gave 162/338 against 163/338 (p = 1), so the quantisation does not explain the gap.

§ **Row 4 is a community row and is not verified.** It was reported by
[@nextgenerationlabs](https://github.com/nextgenerationlabs) in issue
[#1](https://github.com/Sompote/geotechbenchr/issues/1) without a per-item result file, so it cannot
be re-graded or paired with other rows by `gtb compare`. It uses the harness's own `python` agent,
which is a different protocol from the `direct` and `vote` rows above, and it uses NVFP4-quantised
weights. It is therefore not a like-for-like comparison with the paper's Qwen rows, and it has no
baseline. ‡ Of its 338 problems, 323 ran with a 250,000-token output cap and `--max-steps 1000`,
whereas 15 early problems ran with a 32,000-token cap (14 of them also with `--max-steps 12`),
although none of those 15 reached either cap. Two problems (M4P-463, M4P-473) failed under the caps
and were re-run with the caps lifted, and the passing attempt was kept, so the count may be up to 2
problems (0.6 points) above that of a single clean run. The `run_python` tool ran without a sandbox
and the executed code was not logged, so reading the answer key cannot be ruled out. The submitter's
check, a keyword search of the final answers, found no sign of it. To add a verified row, submit the
run folder (`items.jsonl`, `summary.json`, `config.json`) from one `gtb run` with a single
configuration.

Compare open-model rows only at the same output budget, because a reply cut off before its JSON
block scores zero. The paper's agent rows (1–3) ran each problem as a single TellusHive agent with
calculation tools over MCP. The Claude row reran the 81 problems reworded in v0.4.1 and keeps
the earlier answers, re-graded with the v0.4.1 keys, on the 257 problems whose wording did not
change. Each fine-tuned row comes from one training seed. The full table with per-method accuracy
and notes is in [LEADERBOARD.md](LEADERBOARD.md), and `leaderboard/items/` holds the pass or fail of
every problem for every *paper* row, so any two rows, or your own run, can be compared with `gtb compare`.

## Install

```bash
git clone https://github.com/Sompote/geotechbenchr.git
cd geotechbenchr
python -m venv .venv && source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[all]"          # or ".[anthropic]", ".[openai]", or "." for offline use only
gtb list                         # splits, item counts, data checksum
```

`gtb` is also available as `python -m geotechbench`. Check the install without any model or
key: `gtb run --model dummy/oracle --limit 20` must score 100 % and `dummy/empty` 0 %.

## Quick start

```bash
# 1. Claude through the API (ANTHROPIC_API_KEY, or an `ant auth login` profile)
gtb run --model anthropic/claude-opus-5-5 --effort high --n-concurrent 8

# 2. Claude through Claude Code on this computer: uses your Claude login, no API key
gtb run --model claude-code/opus --n-concurrent 3

# 3. A local open model served with vLLM (OpenAI-compatible endpoint)
vllm serve Qwen/Qwen3.8-27B --served-model-name qwen27 --max-model-len 16384
gtb run --model openai/qwen27 --base-url http://localhost:8000/v1 --max-tokens 8192 \
        --extra-body '{"chat_template_kwargs": {"enable_thinking": false}}' --n-concurrent 32

# 4. OpenRouter, DeepSeek or OpenAI
export OPENROUTER_API_KEY=...
gtb run --model openai/deepseek/deepseek-chat --base-url https://openrouter.ai/api/v1 \
        --api-key-env OPENROUTER_API_KEY
```

Every run prints its progress and ends with a summary like this:

```
openai/qwen27  agent=direct  split=holdout_v1
  correct 175/338 = 51.8 %  (95 % CI 46.5-57.1)  errors 0
  answered 280, correct when answered 62.5 %
  pile_axial             35/62    56.5 %
  ...
```

## How a run works

Each problem is sent with one fixed system prompt (a senior geotechnical engineer, work step
by step, follow the stated office rules, end with a ```` ```json ```` block of answers) and a
user prompt made of the problem statement and the list of quantities and units to report
(`gtb show GT-001` prints exactly what the model receives). The harness reads the **last**
JSON block of the reply, after any `</think>` section, and grades it:

* a number passes when |given − reference| ≤ |reference| × tolerance / 100, in the stated unit;
* a verdict ("adequate" / "not adequate") passes on an exact match after normalisation;
* an item is correct only when every one of its quantities passes; a reply cut off before the
  JSON block scores zero, so a model that runs out of tokens loses the item.

### Agents

| Agent | What it does | Typical use |
|---|---|---|
| `direct` | one request per problem | the standard score |
| `vote` | `--n-samples` independent answers (default 8, temperature 0.6 for open models), graded on the majority answer; agreement is measured without the reference | self-consistency; also reports pass@N and how often the majority is right |
| `python` | tool loop: the model may call `run_python` (up to `--max-steps` times) and must still end with the JSON block | tool-assisted calculation |

The `python` agent runs code written by the model in a separate Python process, in a temporary
folder, with a time limit. That is isolation, not a sandbox: use the Docker image below when
you evaluate a model you do not trust.

### Providers

| Model string | Backend | Credentials and notes |
|---|---|---|
| `anthropic/<model>` | Anthropic API via the official `anthropic` SDK | `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN` or an `ant auth login` profile. Adaptive thinking and `--effort high` by default (`--thinking omit`, `--effort none` for models without them). Sampling parameters are not sent. Refusal fallbacks are **off** so the named model is the one scored; `--fallbacks` turns them on and the model that answered is recorded. |
| `openai/<model>` | any OpenAI-compatible server via the `openai` SDK | `--base-url` and `--api-key-env` (default `OPENAI_API_KEY`; local servers accept any value). `--extra-body` passes server fields such as `chat_template_kwargs`. Greedy by default (`--temperature 0`). |
| `claude-code/<alias>` | `claude -p` on this computer | your Claude Code login; calls count against your plan's limits. Each call runs with no tools, MCP, settings or CLAUDE.md from an empty folder. `ANTHROPIC_API_KEY` is removed from the call unless `--cc-use-api-key`. When the plan limit is hit five times in a row the run stops; log in again (or wait) and `--resume`. |
| `dummy/oracle`, `dummy/empty` | offline | for testing the harness |

### Options worth knowing

| Option | Default | Meaning |
|---|---|---|
| `--split` | `holdout_v1` | `holdout_v1`, `train_v1`, `all`, or the upstream `eval` / `test` fields |
| `--data-version` | `0.4.1` | benchmark release used by the paper and the leaderboard; `0.4` is the earlier release |
| `--method` | all | e.g. `--method shallow_bearing slope_stability` |
| `--ids`, `--limit` | – | run chosen items, or the first N (smoke tests) |
| `--n-concurrent` | 4 | parallel requests |
| `--max-tokens` | 16000 | output budget per request (we report open models at 8,192) |
| `--seed` | 0 | passed to servers that accept it; vote sample k uses seed + k |
| `--resume runs/<folder>` | – | continue a stopped run; failed items are retried |

## Results, comparison and the leaderboard

A run writes `runs/<UTC time>__<agent>__<model>/` with `config.json` (everything needed to repeat
it), `items.jsonl` (every reply, parsed answer, grade, token count and time) and `summary.json`
(score, Wilson 95 % interval, per-method results, tokens, served model).

```bash
gtb summary runs/<folder>                       # print the score again
gtb compare runs/<folder A> runs/<folder B>     # paired test on the common items (exact McNemar)
gtb compare runs/<folder> qwen3-8-27b-direct-greedy-8-192-tok  # against a leaderboard row
gtb submit runs/<folder> --name "My model" --notes "how it was run"
gtb leaderboard                                 # print; --write regenerates LEADERBOARD.md
```

Report a new model with the `direct` agent on `holdout_v1` and state the token budget. Two
results that differ by a few points are usually not different: on 338 items the 95 % interval
is about ±5 points, so use `gtb compare` before claiming a gain.

## Docker (optional)

```bash
docker build -t geotechbench .
docker run --rm -e ANTHROPIC_API_KEY -v "$PWD/runs:/work/runs" geotechbench \
       run --model anthropic/claude-opus-5-5 --n-concurrent 8
# a vLLM server on the host
docker run --rm --add-host=host.docker.internal:host-gateway -v "$PWD/runs:/work/runs" geotechbench \
       run --model openai/qwen27 --base-url http://host.docker.internal:8000/v1 --agent python
```

The image contains the harness, both SDKs and the data, and runs as an unprivileged user, so
the `python` agent's code stays inside the container. Claude Code is not included, since it
needs your interactive login; run `claude-code/` models outside Docker.

## Harbor tasks

The `harbor/` folder packages the same v0.4.1 items as tasks in the
[Harbor](https://github.com/laude-institute/harbor) format, so any Harbor agent (Claude Code,
Terminus-2, oracle, no-op) can be run on `holdout_v1` (338 tasks) or `train_v1` (680 tasks) with
`cd harbor && harbor run -p datasets/holdout_v1 -a oracle`. Each task runs in its own container
and is graded by the same rules as this harness. See `harbor/README.md` for the agents, the
host Claude Code agent that uses your own login, and how to rebuild the tasks with
`adapter/build_tasks.py`. This folder replaces the earlier `Sompote/geotechbench-harbor`
repository, whose history it keeps.

## Fine-tuned and local models

Any model you can serve behind an OpenAI-compatible endpoint can be scored, which is how the
fine-tuned Qwen rows were produced: merge the LoRA adapter into the base model (or load it as a
vLLM LoRA module), `vllm serve` it, and run `gtb run --model openai/<served-name> --base-url ...`.
Use `train_v1` for any training or prompt tuning and keep `holdout_v1` for the final score, since
the two share no template or source example.

## Repository layout

```
geotechbench/            the harness (dataset, prompts, grading, providers, agents, runner, CLI)
geotechbench/data/       items.jsonl (v0.4.1), items_v0.4.jsonl (v0.4) and splits.json
leaderboard/entries/     one JSON per leaderboard row
leaderboard/items/       per-item pass/fail for each row
docs/METHODOLOGY.md      split, protocol and how the paper conditions were run
tools/import_paper.py    rebuilds the leaderboard from the paper's result files (--check)
tests/                   offline tests (pytest)
Dockerfile               optional container
harbor/                  the items as Harbor tasks (adapter, agents, datasets/holdout_v1, datasets/train_v1)
```

## Data, licence and citation

The problems are the public tier of GeoTechBench by
[tipokkitkobsin](https://github.com/tipokkitkobsin/geotechbench-v0.4-public): v0.4.1 (commit
`f63c914`, the default) and v0.4 (commit `50dd4a2`). The v0.4.1 changelog and the list of
changed keys are in `docs/v0.4.1/`.
The harness code is MIT-licensed; the problems are **not** covered by that licence, see
[DATA_NOTICE.md](DATA_NOTICE.md). A sealed tier of 368 problems is held back by the benchmark
author to keep an uncontaminated test; it is not in this repository.

If you use the harness or the leaderboard, please cite this repository ([CITATION.cff](CITATION.cff))
and the benchmark.
