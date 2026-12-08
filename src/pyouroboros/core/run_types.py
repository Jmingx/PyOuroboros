"""Run-level configuration and result objects."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from typing import TYPE_CHECKING

from pyouroboros.core.ids import RunId
from pyouroboros.core.message import Message
from pyouroboros.core.model import ModelConfig, Usage
from pyouroboros.core.queue import QueueMode
from pyouroboros.core.tool import ToolExecutionMode

if TYPE_CHECKING:
    from pyouroboros.core.conversation import MessageSource


class RunStatus(StrEnum):
    PENDING = "pending"
    RUNNING = "running"
    CANCELLING = "cancelling"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class RunStopReason(StrEnum):
    FINAL_ANSWER = "final_answer"
    MAX_TURNS = "max_turns"
    LENGTH = "length"
    CONTENT_FILTER = "content_filter"
    PROTOCOL_ERROR = "protocol_error"
    BUDGET_EXHAUSTED = "budget_exhausted"
    NO_PROGRESS = "no_progress"
    CANCELLED = "cancelled"
    ERROR = "error"


@dataclass(frozen=True, slots=True)
class AgentLoopConfig:
    model: ModelConfig
    system_prompt: str = "You are a helpful agent."
    max_turns: int = 50
    tool_execution: ToolExecutionMode = ToolExecutionMode.PARALLEL
    max_parallel_tools: int = 4
    max_tool_calls: int | None = 100
    max_seconds: float | None = None
    no_progress_repeat_limit: int = 3
    steering_mode: QueueMode = QueueMode.ONE_AT_A_TIME
    follow_up_mode: QueueMode = QueueMode.ONE_AT_A_TIME
    message_source: "MessageSource | None" = None


@dataclass(frozen=True, slots=True)
class RunRequest:
    input: Message


@dataclass(frozen=True, slots=True)
class RunResult:
    run_id: RunId
    status: RunStatus
    output: Message | None = None
    usage: Usage = field(default_factory=Usage)
    error: str | None = None
    stop_reason: RunStopReason | None = None
