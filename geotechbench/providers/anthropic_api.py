"""Claude through the Anthropic API, with the official `anthropic` SDK.

Credentials are resolved by the SDK: ANTHROPIC_API_KEY, ANTHROPIC_AUTH_TOKEN, or an
`ant auth login` profile.

Defaults chosen for benchmarking:
- adaptive thinking (`--thinking adaptive`) and `--effort high`; `--thinking omit` and
  `--effort none` leave the fields out for models that do not take them;
- sampling parameters are never sent (current Claude models reject them), so `--temperature`
  is ignored here;
- refusal fallbacks are OFF by default, because a fallback model would answer under the
  name of the model being scored. `--fallbacks` turns on the server-side
  `fallbacks: "default"` routing; the model that actually answered is recorded per item.
"""
from __future__ import annotations

from .base import Generation, Provider, ProviderError, RateLimited

FALLBACK_BETA = "server-side-fallback-2026-07-01"


class AnthropicProvider(Provider):
    supports_tools = True

    def __init__(self, model: str, effort: str | None = "high", thinking: str = "adaptive",
                 fallbacks: bool = False, timeout: float = 900, **_):
        try:
            import anthropic
        except ImportError as e:  # pragma: no cover
            raise SystemExit("pip install 'geotechbench[anthropic]' to use anthropic/<model>") from e
        self._sdk = anthropic
        self.client = anthropic.Anthropic(max_retries=5, timeout=timeout)
        self.model, self.name = model, f"anthropic/{model}"
        self.effort = None if effort in (None, "", "none") else effort
        self.thinking = thinking
        self.fallbacks = fallbacks

    # ---- one request -------------------------------------------------------------
    def _params(self, system, messages, max_tokens, tools=None):
        p = {"model": self.model, "max_tokens": max_tokens, "system": system, "messages": messages}
        if self.thinking == "adaptive":
            p["thinking"] = {"type": "adaptive"}
        if self.effort:
            p["output_config"] = {"effort": self.effort}
        if tools:
            p["tools"] = tools
        return p

    def _call(self, params):
        sdk = self._sdk
        api = self.client.beta.messages if self.fallbacks else self.client.messages
        if self.fallbacks:
            params = {**params, "betas": [FALLBACK_BETA], "fallbacks": "default"}
        try:
            if params["max_tokens"] > 16000:  # long outputs: stream to avoid HTTP timeouts
                with api.stream(**params) as stream:
                    return stream.get_final_message()
            return api.create(**params)
        except sdk.RateLimitError as e:
            raise RateLimited(f"rate limited: {e.message}") from e
        except sdk.APIStatusError as e:
            raise ProviderError(f"API error {e.status_code}: {e.message}") from e
        except sdk.APIConnectionError as e:
            raise ProviderError(f"connection error: {e}") from e

    @staticmethod
    def _text(resp) -> str:
        return "\n".join(b.text for b in resp.content if b.type == "text")

    def _gen(self, resp, text, tool_calls=0, in_tok=0, out_tok=0) -> Generation:
        extra = {}
        if resp.stop_reason == "refusal" and getattr(resp, "stop_details", None):
            extra["refusal_category"] = resp.stop_details.category
        return Generation(text=text, stop=resp.stop_reason or "", served_model=resp.model,
                          input_tokens=in_tok or resp.usage.input_tokens,
                          output_tokens=out_tok or resp.usage.output_tokens,
                          tool_calls=tool_calls, extra=extra)

    # ---- agents ------------------------------------------------------------------
    def generate(self, system, user, *, temperature=None, max_tokens=16000, seed=None):
        resp = self._call(self._params(system, [{"role": "user", "content": user}], max_tokens))
        return self._gen(resp, self._text(resp))

    def generate_with_tools(self, system, user, run_tool, *, temperature=None, max_tokens=16000, max_steps=12):
        from ..pytool import TOOL_DESCRIPTION, TOOL_NAME, TOOL_SCHEMA
        tools = [{"name": TOOL_NAME, "description": TOOL_DESCRIPTION, "input_schema": TOOL_SCHEMA, "strict": True}]
        messages = [{"role": "user", "content": user}]
        texts, calls, tin, tout = [], 0, 0, 0
        resp = None
        for _ in range(max_steps):
            resp = self._call(self._params(system, messages, max_tokens, tools))
            tin += resp.usage.input_tokens
            tout += resp.usage.output_tokens
            texts.append(self._text(resp))
            if resp.stop_reason in ("refusal", "max_tokens", "end_turn", "stop_sequence"):
                break
            messages.append({"role": "assistant", "content": resp.content})  # thinking blocks kept unchanged
            if resp.stop_reason == "pause_turn":
                continue
            results = []
            for b in resp.content:
                if b.type == "tool_use":
                    calls += 1
                    code = b.input.get("code", "") if isinstance(b.input, dict) else ""
                    results.append({"type": "tool_result", "tool_use_id": b.id, "content": run_tool(code)})
            if not results:
                break
            messages.append({"role": "user", "content": results})
        return self._gen(resp, "\n".join(t for t in texts if t), calls, tin, tout)
