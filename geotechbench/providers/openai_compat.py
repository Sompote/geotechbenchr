"""Any OpenAI-compatible chat server, with the official `openai` SDK.

Works with OpenAI, vLLM (`vllm serve ...`), OpenRouter, DeepSeek, Ollama and LM Studio.
--base-url sets the server (default: $OPENAI_BASE_URL or https://api.openai.com/v1) and
--api-key-env names the variable holding the key (default OPENAI_API_KEY; local servers
accept any value). --extra-body passes server-specific fields, for example
'{"chat_template_kwargs": {"enable_thinking": false}}' for Qwen thinking models on vLLM.
"""
from __future__ import annotations

import json
import os

from .base import Generation, Provider, ProviderError, RateLimited


class OpenAICompatProvider(Provider):
    supports_tools = True

    def __init__(self, model: str, base_url: str | None = None, api_key_env: str = "OPENAI_API_KEY",
                 extra_body: dict | None = None, timeout: float = 1800, **_):
        try:
            import openai
        except ImportError as e:  # pragma: no cover
            raise SystemExit("pip install 'geotechbench[openai]' to use openai/<model>") from e
        self._sdk = openai
        base_url = base_url or os.environ.get("OPENAI_BASE_URL") or "https://api.openai.com/v1"
        key = os.environ.get(api_key_env) or "EMPTY"
        self.client = openai.OpenAI(base_url=base_url, api_key=key, max_retries=5, timeout=timeout)
        self.model, self.name = model, f"openai/{model}"
        self.extra_body = extra_body or {}

    def _call(self, **kw):
        sdk = self._sdk
        try:
            return self.client.chat.completions.create(model=self.model, extra_body=self.extra_body or None, **kw)
        except sdk.RateLimitError as e:
            raise RateLimited(f"rate limited: {e}") from e
        except sdk.APIStatusError as e:
            raise ProviderError(f"API error {e.status_code}: {e.message}") from e
        except sdk.APIConnectionError as e:
            raise ProviderError(f"connection error: {e}") from e

    @staticmethod
    def _usage(resp):
        u = getattr(resp, "usage", None)
        return (getattr(u, "prompt_tokens", 0) or 0, getattr(u, "completion_tokens", 0) or 0)

    def generate(self, system, user, *, temperature=0.0, max_tokens=8192, seed=None):
        kw = {"messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
              "max_tokens": max_tokens}
        if temperature is not None:
            kw["temperature"] = temperature
        if seed is not None:
            kw["seed"] = seed
        resp = self._call(**kw)
        ch = resp.choices[0]
        i, o = self._usage(resp)
        return Generation(text=ch.message.content or "", stop=ch.finish_reason or "",
                          served_model=resp.model or self.model, input_tokens=i, output_tokens=o)

    def generate_with_tools(self, system, user, run_tool, *, temperature=0.0, max_tokens=8192, max_steps=12):
        from ..pytool import TOOL_DESCRIPTION, TOOL_NAME, TOOL_SCHEMA
        tools = [{"type": "function", "function": {"name": TOOL_NAME, "description": TOOL_DESCRIPTION,
                                                   "parameters": TOOL_SCHEMA}}]
        messages = [{"role": "system", "content": system}, {"role": "user", "content": user}]
        texts, calls, tin, tout, resp, ch = [], 0, 0, 0, None, None
        for _ in range(max_steps):
            kw = {"messages": messages, "tools": tools, "max_tokens": max_tokens}
            if temperature is not None:
                kw["temperature"] = temperature
            resp = self._call(**kw)
            ch = resp.choices[0]
            i, o = self._usage(resp)
            tin, tout = tin + i, tout + o
            if ch.message.content:
                texts.append(ch.message.content)
            tcs = ch.message.tool_calls or []
            if not tcs:
                break
            messages.append(ch.message.model_dump(exclude_none=True))
            for tc in tcs:
                calls += 1
                try:
                    code = json.loads(tc.function.arguments or "{}").get("code", "")
                except json.JSONDecodeError:
                    code = ""
                out = run_tool(code) if code else "[invalid tool arguments: send {\"code\": \"...\"}]"
                messages.append({"role": "tool", "tool_call_id": tc.id, "content": out})
        return Generation(text="\n".join(texts), stop=(ch.finish_reason if ch else "") or "",
                          served_model=(resp.model if resp else self.model), input_tokens=tin,
                          output_tokens=tout, tool_calls=calls)
