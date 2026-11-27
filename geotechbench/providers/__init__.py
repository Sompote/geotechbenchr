"""Model providers. A model string is `<provider>/<model>`:

  anthropic/claude-opus-5-5          Claude API (pip install geotechbench[anthropic])
  openai/<model>                     any OpenAI-compatible server: OpenAI, vLLM, OpenRouter,
                                     DeepSeek, Ollama, LM Studio (pip install geotechbench[openai];
                                     set --base-url and the key env var)
  claude-code/<opus|sonnet|...>      headless Claude Code on this computer (`claude -p`),
                                     uses your Claude login, no API key
  dummy/oracle | dummy/empty         offline test providers (perfect answers / no answers)
"""
from __future__ import annotations

from .base import Generation, Provider, ProviderError, RateLimited


def make_provider(model: str, **kw) -> Provider:
    if "/" not in model:
        raise SystemExit(f"model must look like <provider>/<model>, got '{model}'")
    kind, name = model.split("/", 1)
    if kind == "anthropic":
        from .anthropic_api import AnthropicProvider
        return AnthropicProvider(name, **kw)
    if kind == "openai":
        from .openai_compat import OpenAICompatProvider
        return OpenAICompatProvider(name, **kw)
    if kind == "claude-code":
        from .claude_code import ClaudeCodeProvider
        return ClaudeCodeProvider(name, **kw)
    if kind == "dummy":
        from .dummy import DummyProvider
        return DummyProvider(name, **kw)
    raise SystemExit(f"unknown provider '{kind}' (anthropic, openai, claude-code, dummy)")


__all__ = ["Generation", "Provider", "ProviderError", "RateLimited", "make_provider"]
