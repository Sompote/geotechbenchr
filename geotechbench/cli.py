"""`gtb` command line.

  gtb list                               splits, item counts per method, data checksum
  gtb show GT-001                        one item: statement, requested quantities, tolerance
  gtb run --model PROVIDER/MODEL ...     evaluate a model (see README for every option)
  gtb run --resume runs/<folder>         continue a stopped run
  gtb summary runs/<folder>              print a run's score again
  gtb compare A B                        paired comparison (run folders or leaderboard slugs)
  gtb submit runs/<folder> --name NAME   add a run to the leaderboard
  gtb leaderboard [--write]              print the leaderboard / write LEADERBOARD.md
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .dataset import DEFAULT_VERSION, METHODS, VERSIONS, load_items, select, sha256, split_names


def cmd_list(a):
    v = a.data_version
    print(f"GeoTechBench harness {__version__}; data v{v} (default v{DEFAULT_VERSION}); "
          f"sha256 {'OK' if sha256(v) == VERSIONS[v][1] else 'CHANGED'}")
    for sp in split_names():
        its = select(sp, version=v)
        per = {m: sum(1 for it in its if it["method"] == m) for m in METHODS}
        print(f"  {sp:12s} {len(its):5d} items  " + "  ".join(f"{m}={n}" for m, n in per.items() if n))


def cmd_show(a):
    it = next((i for i in load_items(a.data_version) if i["problem_id"] == a.problem_id), None)
    if not it:
        raise SystemExit(f"no item {a.problem_id}")
    from .prompts import user_prompt
    print(f"{it['problem_id']}  method={it['method']}  family={it['family']}\n")
    print(user_prompt(it))
    if a.answers:
        print("\nreference:", json.dumps([{k: q[k] for k in ('name', 'value', 'unit', 'tolerance_pct')} for q in it["answers"]], indent=1))


def cmd_run(a):
    from .runner import run
    extra = json.loads(a.extra_body) if a.extra_body else None
    cfg = {"model": a.model, "agent": a.agent, "split": a.split, "methods": a.method, "ids": a.ids,
           "limit": a.limit, "n_concurrent": a.n_concurrent, "n_samples": a.n_samples,
           "temperature": a.temperature, "max_tokens": a.max_tokens, "max_steps": a.max_steps,
           "tool_timeout": a.tool_timeout, "seed": a.seed, "out_dir": a.out_dir, "resume": a.resume,
           "base_url": a.base_url, "api_key_env": a.api_key_env, "extra_body": extra, "effort": a.effort,
           "thinking": a.thinking, "data_version": a.data_version, "fallbacks": a.fallbacks or None, "cc_use_api_key": a.cc_use_api_key or None}
    if not a.resume and not a.model:
        raise SystemExit("--model is required (e.g. anthropic/claude-opus-5-5, openai/qwen, claude-code/opus)")
    if a.agent == "vote" and a.temperature == 0:
        print("note: --agent vote with temperature 0 gives identical samples; using temperature 0.6")
        cfg["temperature"] = 0.6
    run(cfg)


def cmd_summary(a):
    from .runner import print_summary
    print_summary(json.loads((Path(a.run) / "summary.json").read_text()))


def cmd_compare(a):
    from .leaderboard import compare
    print(compare(a.a, a.b))


def cmd_submit(a):
    from .leaderboard import entry_from_run
    p = entry_from_run(Path(a.run), a.name, a.notes, a.kind)
    print(f"added {p}; run `gtb leaderboard --write` to refresh LEADERBOARD.md")


def cmd_leaderboard(a):
    from .leaderboard import build_markdown, load_entries, render
    if a.write:
        Path("LEADERBOARD.md").write_text(build_markdown(a.split))
        print("wrote LEADERBOARD.md")
    else:
        print(render(load_entries(a.split), a.split))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="gtb", description="GeoTechBench evaluation harness")
    ap.add_argument("--version", action="version", version=__version__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("list", help="splits and item counts")
    p.add_argument("--data-version", default=DEFAULT_VERSION, choices=list(VERSIONS)); p.set_defaults(fn=cmd_list)
    p = sub.add_parser("show", help="print one item")
    p.add_argument("problem_id"); p.add_argument("--answers", action="store_true", help="also print the reference answers")
    p.add_argument("--data-version", default=DEFAULT_VERSION, choices=list(VERSIONS))
    p.set_defaults(fn=cmd_show)

    p = sub.add_parser("run", help="evaluate a model")
    p.add_argument("--model", help="provider/model: anthropic/..., openai/..., claude-code/..., dummy/oracle")
    p.add_argument("--agent", default="direct", choices=["direct", "vote", "python"],
                   help="direct: one answer; vote: majority of --n-samples; python: tool loop with run_python")
    p.add_argument("--split", default="holdout_v1", help="holdout_v1 (default), train_v1, all, eval, test")
    p.add_argument("--data-version", default=DEFAULT_VERSION, choices=list(VERSIONS),
                   help="benchmark release (0.4.1 default, used by the paper; 0.4 is the earlier release)")
    p.add_argument("--method", nargs="*", choices=METHODS, help="only these methods")
    p.add_argument("--ids", nargs="*", help="only these problem ids")
    p.add_argument("--limit", type=int, default=0, help="first N items only (smoke test)")
    p.add_argument("--n-concurrent", type=int, default=4)
    p.add_argument("--n-samples", type=int, default=8, help="samples per item for --agent vote")
    p.add_argument("--temperature", type=float, default=0.0, help="ignored by anthropic/ and claude-code/")
    p.add_argument("--max-tokens", type=int, default=16000)
    p.add_argument("--max-steps", type=int, default=12, help="tool-loop steps for --agent python")
    p.add_argument("--tool-timeout", type=int, default=30, help="seconds per run_python call")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--out-dir", default="runs")
    p.add_argument("--resume", help="continue a run folder")
    g = p.add_argument_group("openai-compatible servers")
    g.add_argument("--base-url"); g.add_argument("--api-key-env", default="OPENAI_API_KEY")
    g.add_argument("--extra-body", help='JSON, e.g. \'{"chat_template_kwargs": {"enable_thinking": false}}\'')
    g = p.add_argument_group("Claude (anthropic/ and claude-code/)")
    g.add_argument("--effort", default="high", help="low|medium|high|xhigh|max|none")
    g.add_argument("--thinking", default="adaptive", choices=["adaptive", "omit"], help="anthropic/ only")
    g.add_argument("--fallbacks", action="store_true", help="anthropic/ only: server-side refusal fallbacks (off for fair scoring)")
    g.add_argument("--cc-use-api-key", action="store_true", help="claude-code/ only: keep ANTHROPIC_API_KEY instead of the login")
    p.set_defaults(fn=cmd_run)

    p = sub.add_parser("summary", help="print a run's score"); p.add_argument("run"); p.set_defaults(fn=cmd_summary)
    p = sub.add_parser("compare", help="paired comparison of two results")
    p.add_argument("a"); p.add_argument("b"); p.set_defaults(fn=cmd_compare)
    p = sub.add_parser("submit", help="add a run to the leaderboard")
    p.add_argument("run"); p.add_argument("--name", required=True); p.add_argument("--notes", default="")
    p.add_argument("--kind", default="score", choices=["score", "oracle", "partial"])
    p.set_defaults(fn=cmd_submit)
    p = sub.add_parser("leaderboard", help="show or write the leaderboard")
    p.add_argument("--split", default="holdout_v1"); p.add_argument("--write", action="store_true")
    p.set_defaults(fn=cmd_leaderboard)

    a = ap.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
