"""Immutable event facts. EventBus lives in runtime.event_bus."""

from __future__ import annotations

from dataclasses import dataclass

from pyouroboros.core.approval import ApprovalDecision, ApprovalRequest
from pyouroboros.core.ids import RunId
from pyouroboros.core.message import Message, ToolCall, ToolResult
from pyouroboros.core.model import ModelStopReason, Usage
from pyouroboros.core.run_types import RunResult


@dataclass(frozen=True, slots=True)
class RunStarted:
    run_id: RunId
    session_id: str
    input: Message


@dataclass(frozen=True, slots=True)
class TurnStarted:
    run_id: RunId
    turn: int


@dataclass(frozen=True, slots=True)
class ModelDelta:
    run_id: RunId
    text: str


@dataclass(frozen=True, slots=True)
class ModelFinished:
    run_id: RunId
    content: str
    stop_reason: ModelStopReason
    usage: Usage


@dataclass(frozen=True, slots=True)
class ToolStarted:
    run_id: RunId
    call: ToolCall


@dataclass(frozen=True, slots=True)
class ToolFinished:
    run_id: RunId
    call: ToolCall
    result: ToolResult


@dataclass(frozen=True, slots=True)
class ApprovalRequested:
    run_id: RunId
    request: ApprovalRequest


@dataclass(frozen=True, slots=True)
class ApprovalResolved:
    run_id: RunId
    decision: ApprovalDecision


@dataclass(frozen=True, slots=True)
class RunFinished:
    result: RunResult


Event = (
    RunStarted
    | TurnStarted
    | ModelDelta
    | ModelFinished
    | ToolStarted
    | ToolFinished
    | ApprovalRequested
    | ApprovalResolved
    | RunFinished
)
