"""Claude through headless Claude Code (`claude -p`) on this computer.

Uses the Claude login of the local Claude Code install, so no API key is needed (calls
count against your plan's usage limits). Each call runs with no tools, no MCP servers,
no settings and no CLAUDE.md, from an empty folder, so only the benchmark prompt reaches
the model. ANTHROPIC_API_KEY is removed from the call's environment unless
--cc-use-api-key is given, because Claude Code prefers an API key over the login.

Model names are Claude Code aliases or IDs: opus, sonnet, haiku, claude-opus-5-5, ...
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile

from .base import Generation, Provider, ProviderError, RateLimited

LIMIT_WORDS = ("hit your", "usage limit", "rate limit", "limit reached")


class ClaudeCodeProvider(Provider):
    supports_tools = False

    def __init__(self, model: str, effort: str | None = "high", cc_use_api_key: bool = False,
                 timeout: float = 1800, claude_bin: str = "claude", **_):
        self.bin = shutil.which(claude_bin)
        if not self.bin:
            raise SystemExit("claude-code provider: the `claude` command was not found on PATH")
        self.model, self.name = model, f"claude-code/{model}"
        self.effort = None if effort in (None, "", "none") else effort
        self.keep_key = cc_use_api_key
        self.timeout = timeout
        self.cwd = tempfile.mkdtemp(prefix="gtb_cc_")

    def _env(self):
        env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE_CODE_")}
        if not self.keep_key:
            env.pop("ANTHROPIC_API_KEY", None)
        return env

    def generate(self, system, user, *, temperature=None, max_tokens=0, seed=None):
        cmd = [self.bin, "-p", "--model", self.model, "--output-format", "json", "--tools", "",
               "--strict-mcp-config", "--setting-sources", "", "--disable-slash-commands",
               "--no-session-persistence", "--system-prompt", system]
        if self.effort:
            cmd += ["--effort", self.effort]
        try:
            p = subprocess.run(cmd, input=user, capture_output=True, text=True, cwd=self.cwd,
                               env=self._env(), timeout=self.timeout)
        except subprocess.TimeoutExpired as e:
            raise ProviderError(f"claude -p timed out after {self.timeout} s") from e
        try:
            d = json.loads(p.stdout)
        except json.JSONDecodeError as e:
            raise ProviderError(f"claude -p gave no JSON: {(p.stdout + p.stderr)[-300:]}") from e
        text = d.get("result", "") or ""
        if d.get("is_error"):
            if any(w in text.lower() for w in LIMIT_WORDS):
                raise RateLimited(text[:300])
            raise ProviderError(text[:300])
        mu = d.get("modelUsage") or {}
        served = next(iter(mu), self.model)
        u = d.get("usage") or {}
        return Generation(text=text, stop=d.get("stop_reason") or "end_turn", served_model=served,
                          input_tokens=(u.get("input_tokens") or 0) + (u.get("cache_read_input_tokens") or 0)
                          + (u.get("cache_creation_input_tokens") or 0),
                          output_tokens=u.get("output_tokens") or 0,
                          extra={"cost_usd_list_price": d.get("total_cost_usd")})
