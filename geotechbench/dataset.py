"""Benchmark items and splits.

Two releases of the GeoTechBench public tier are bundled (1,018 items, 2,227 graded
quantities each, same problem_ids):
  0.4.1 (default)  items.jsonl       upstream commit f63c914: 258 statements reworded so the
                                     intended method or convention is stated, 49 keys corrected
  0.4              items_v0.4.jsonl  upstream commit 50dd4a2: the release the paper's runs used
splits.json holds named item lists; `holdout_v1` / `train_v1` are the group-wise split used
in the accompanying paper (no template or source example on both sides); ids and groups
are the same in both releases.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
SPLITS = DATA / "splits.json"
VERSIONS = {
    "0.4.1": (DATA / "items.jsonl", "e09e0f3cbf03cfb173c260f9d4305c0511eb9eee2a99392a4b4a860d51c5b93c"),
    "0.4": (DATA / "items_v0.4.jsonl", "44f435bfc8a988463a337004855e9136b1e2219375ab80f3e3c6ee4bd8a587ff"),
}
DEFAULT_VERSION = "0.4.1"
ITEMS, ITEMS_SHA256 = VERSIONS[DEFAULT_VERSION]

METHODS = ["pile_axial", "pile_group", "retaining_wall", "seepage",
           "shallow_bearing", "shallow_settlement", "slope_stability"]


def _check(version: str) -> str:
    if version not in VERSIONS:
        raise SystemExit(f"unknown data version '{version}'; choose from {', '.join(VERSIONS)}")
    return version


def sha256(version: str = DEFAULT_VERSION) -> str:
    return hashlib.sha256(VERSIONS[_check(version)][0].read_bytes()).hexdigest()


def load_items(version: str = DEFAULT_VERSION) -> list[dict]:
    with open(VERSIONS[_check(version)][0], encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def split_names() -> list[str]:
    return ["all"] + sorted(json.loads(SPLITS.read_text())) + ["eval", "test"]


def select(split: str = "holdout_v1", methods: list[str] | None = None, ids: list[str] | None = None,
           limit: int = 0, version: str = DEFAULT_VERSION) -> list[dict]:
    """Items of a split, optionally narrowed by method, id list and a count limit.

    Split names: 'all', a key of splits.json (e.g. 'holdout_v1', 'train_v1'), or the
    upstream 'eval' / 'test' field carried by each item.
    """
    items = load_items(version)
    if split == "all":
        chosen = items
    elif split in ("eval", "test"):
        chosen = [it for it in items if it.get("split") == split]
    else:
        splits = json.loads(SPLITS.read_text())
        if split not in splits:
            raise SystemExit(f"unknown split '{split}'; choose from {', '.join(split_names())}")
        keep = set(splits[split])
        chosen = [it for it in items if it["problem_id"] in keep]
    if methods:
        chosen = [it for it in chosen if it["method"] in methods]
    if ids:
        want = set(ids)
        chosen = [it for it in chosen if it["problem_id"] in want]
    return chosen[:limit] if limit else chosen


def unchanged_since_v04(version: str = DEFAULT_VERSION) -> set[str]:
    """problem_ids whose statement is identical in v0.4 and `version` (answers given to the v0.4
    wording can be re-graded with the newer keys only on these)."""
    old = {it["problem_id"]: it["statement"] for it in load_items("0.4")}
    return {it["problem_id"] for it in load_items(version) if old.get(it["problem_id"]) == it["statement"]}
