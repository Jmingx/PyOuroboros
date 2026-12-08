"""Model contracts and value objects."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum

from pyouroboros.core.message import Message
from pyouroboros.core.tool import ToolSpec


class ModelStopReason(StrEnum):
    STOP = "stop"
    LENGTH = "length"
    TOOL_CALLS = "tool_calls"
    CONTENT_FILTER = "content_filter"
    ERROR = "error"
    UNKNOWN = "unknown"


@dataclass(frozen=True, slots=True)
class Usage:
    prompt_tokens: int = 0
    completion_tokens: int = 0

    @property
    def total_tokens(self) -> int:
        return self.prompt_tokens + self.completion_tokens


@dataclass(frozen=True, slots=True)
class ModelConfig:
    provider: str
    model: str
    temperature: float | None = None


@dataclass(frozen=True, slots=True)
class ModelCall:
    messages: tuple[Message, ...]
    tools: tuple[ToolSpec, ...] = ()
    model: ModelConfig | None = None
    stream: bool = True


@dataclass(frozen=True, slots=True)
class ModelResponse:
    message: Message
    usage: Usage = field(default_factory=Usage)
    stop_reason: ModelStopReason = ModelStopReason.UNKNOWN
    raw_stop_reason: str | None = None
