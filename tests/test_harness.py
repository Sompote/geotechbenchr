import json

from geotechbench.dataset import ITEMS_SHA256, VERSIONS, select, sha256, unchanged_since_v04
from geotechbench.runner import run


def _cfg(tmp_path, **kw):
    cfg = {"model": "dummy/oracle", "agent": "direct", "split": "holdout_v1", "methods": None, "ids": None,
           "limit": 12, "n_concurrent": 4, "n_samples": 3, "temperature": 0.6, "max_tokens": 1000,
           "max_steps": 4, "tool_timeout": 10, "seed": 0, "out_dir": str(tmp_path), "resume": None}
    cfg.update(kw)
    return cfg


def test_data_pinned_and_splits():
    assert sha256() == ITEMS_SHA256
    for v, (_, pin) in VERSIONS.items():
        assert sha256(v) == pin and len(select("all", version=v)) == 1018
    hold = {i["problem_id"] for i in select("holdout_v1")}
    assert len(hold & unchanged_since_v04()) == 257
    assert len(select("all")) == 1018 and len(select("holdout_v1")) == 338 and len(select("train_v1")) == 680
    assert not {i["problem_id"] for i in select("holdout_v1")} & {i["problem_id"] for i in select("train_v1")}


def test_oracle_scores_100_and_empty_scores_0(tmp_path):
    out = run(_cfg(tmp_path))
    assert json.loads((out / "summary.json").read_text())["accuracy_pct"] == 100.0
    out = run(_cfg(tmp_path, model="dummy/empty"))
    assert json.loads((out / "summary.json").read_text())["accuracy_pct"] == 0.0


def test_vote_and_python_agents(tmp_path):
    s = json.loads((run(_cfg(tmp_path, agent="vote")) / "summary.json").read_text())
    assert s["pass_at_n_pct"] == 100.0 and s["majority_agree"]["items"] == 12
    out = run(_cfg(tmp_path, agent="python", limit=3))
    rec = json.loads((out / "items.jsonl").read_text().splitlines()[0])
    assert rec["tool_calls"] == 1 and rec["extra"]["tool_check"] == "2"


def test_oracle_on_v04_data(tmp_path):
    out = run(_cfg(tmp_path, data_version="0.4", limit=30))
    s = json.loads((out / "summary.json").read_text())
    assert s["accuracy_pct"] == 100.0 and s["data_version"] == "0.4"


def test_resume_skips_done_items(tmp_path):
    out = run(_cfg(tmp_path, limit=5))
    n0 = len((out / "items.jsonl").read_text().splitlines())
    run(_cfg(tmp_path, limit=5, resume=str(out)))
    assert len((out / "items.jsonl").read_text().splitlines()) == n0
