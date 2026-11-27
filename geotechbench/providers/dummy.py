"""Offline providers for testing the harness without any model.

dummy/oracle answers every item with its reference values (expected score 100 %).
dummy/empty never gives an answer block (expected score 0 %).
"""
from __future__ import annotations

import json

from ..dataset import load_items
from .base import Generation, Provider


class DummyProvider(Provider):
    supports_tools = True

    def __init__(self, mode: str, data_version: str = "0.4.1", **_):
        if mode not in ("oracle", "empty"):
            raise SystemExit("dummy provider: use dummy/oracle or dummy/empty")
        self.name = f"dummy/{mode}"
        self.mode = mode
        self._by_statement = {it["statement"].strip(): it for it in load_items(data_version)}

    def _answer(self, user: str) -> str:
        if self.mode == "empty":
            return "I cannot solve this."
        statement = user.split("\n\nReport these quantities:")[0].strip()
        it = self._by_statement[statement]
        ans = {a["name"]: a["value"] for a in it["answers"]}
        return "Reference answer.\n```json\n" + json.dumps({"answers": ans}) + "\n```"

    def generate(self, system, user, *, temperature=None, max_tokens=0, seed=None):
        return Generation(text=self._answer(user), stop="end_turn", served_model=self.name)

    def generate_with_tools(self, system, user, run_tool, *, temperature=None, max_tokens=0, max_steps=8):
        out = run_tool("print(1 + 1)")
        g = self.generate(system, user)
        g.tool_calls, g.extra = 1, {"tool_check": out}
        return g
