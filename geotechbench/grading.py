"""Answer parsing, the benchmark grading rule, majority voting and statistics.

Grading rule (GeoTechBench v0.4): a numeric quantity passes when
|given - reference| <= |reference| * tolerance_pct / 100 in the stated unit; a verdict
passes on an exact match after normalisation. An item is correct only if every
quantity passes.
"""
from __future__ import annotations

import json
import math
import re

_JSON_RE = re.compile(r"```json\s*(\{.*?\})\s*```", re.S)


def parse_answers(text: str | None) -> dict | None:
    """Return {name: value} from the last ```json block of a reply, or None."""
    text = (text or "").split("</think>")[-1]
    for raw in reversed(_JSON_RE.findall(text)):
        try:
            obj = json.loads(raw)
        except json.JSONDecodeError:
            continue
        ans = obj.get("answers", obj) if isinstance(obj, dict) else None
        if isinstance(ans, dict):
            return ans
    return None


def _norm(s) -> str:
    return re.sub(r"\s+", " ", str(s).strip().lower().replace("_", " "))


def _to_float(v):
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v)
    if isinstance(v, str):
        m = re.search(r"[-+]?\d[\d,]*\.?\d*(?:[eE][-+]?\d+)?", v)
        if m:
            return float(m.group(0).replace(",", ""))
    return None


def grade(item: dict, answers: dict | None) -> tuple[bool, list[dict]]:
    detail = []
    for a in item["answers"]:
        given = None if answers is None else answers.get(a["name"])
        ref = a["value"]
        if isinstance(ref, str):
            ok = given is not None and _norm(given) == _norm(ref)
        else:
            g = _to_float(given)
            ok = g is not None and abs(g - ref) <= abs(ref) * a["tolerance_pct"] / 100.0
        detail.append({"name": a["name"], "unit": a["unit"], "ref": ref, "given": given, "pass": ok})
    return all(d["pass"] for d in detail), detail


def same_answer(a: dict, b: dict, rel: float = 0.01) -> bool:
    """Two answer sets agree when every quantity matches within `rel` (numbers) or exactly."""
    if set(a) != set(b):
        return False
    for k in a:
        x, y = _to_float(a[k]), _to_float(b[k])
        if x is not None and y is not None:
            if abs(x - y) > rel * max(abs(x), abs(y), 1e-12):
                return False
        elif _norm(a[k]) != _norm(b[k]):
            return False
    return True


def majority(answer_sets: list[dict | None]) -> tuple[dict | None, int]:
    """Most common answer set among samples (no reference used). Returns (answers, votes)."""
    cand = [a for a in answer_sets if a]
    best, votes = None, 0
    for a in cand:
        n = sum(same_answer(a, b) for b in cand)
        if n > votes:
            best, votes = a, n
    return best, votes


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return 0.0, 0.0
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return 100 * (c - h), 100 * (c + h)


def mcnemar(only_a: int, only_b: int) -> float:
    """Exact two-sided McNemar p-value from the discordant counts."""
    n = only_a + only_b
    if n == 0:
        return 1.0
    k = min(only_a, only_b)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)
