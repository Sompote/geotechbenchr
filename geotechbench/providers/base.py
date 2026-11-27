from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable


class ProviderError(RuntimeError):
    """A call that failed; the item is recorded with status 'error' and rerun on --resume."""


class RateLimited(ProviderError):
    """Usage or rate limit reached; the runner stops after repeated hits."""


@dataclass
class Generation:
    text: str
    stop: str = ""                      # end_turn, max_tokens, length, refusal, ...
    served_model: str = ""              # model that actually answered
    input_tokens: int = 0
    output_tokens: int = 0
    tool_calls: int = 0
    extra: dict = field(default_factory=dict)


ToolFn = Callable[[str], str]


class Provider:
    """Interface every provider implements."""

    name: str = ""
    supports_tools: bool = False

    def generate(self, system: str, user: str, *, temperature: float | None, max_tokens: int,
                 seed: int | None = None) -> Generation:
        raise NotImplementedError

    def generate_with_tools(self, system: str, user: str, run_tool: ToolFn, *, temperature: float | None,
                            max_tokens: int, max_steps: int) -> Generation:
        raise ProviderError(f"{self.name} does not support the python agent")
