"""Run state: budgets, conversation projection, and queues."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field

from pyouroboros.core.budget import NoProgressGuard, RunBudget
from pyouroboros.core.conversation import Conversation
from pyouroboros.core.ids import RunId
from pyouroboros.core.message import Message, ToolCall, ToolResult
from pyouroboros.core.model import ModelResponse, Usage
from pyouroboros.core.queue import MessageQueue
from pyouroboros.core.run_types import AgentLoopConfig, RunResult, RunStatus, RunStopReason
from pyouroboros.core.session import Session


class RunClosedError(RuntimeError):
    """Raised when steering/follow-up targets a terminal Run."""


@dataclass
class Run:
    id: RunId
    config: AgentLoopConfig
    session: Session
    status: RunStatus = RunStatus.RUNNING
    cancel_event: asyncio.Event = field(default_factory=asyncio.Event)
    usage: Usage = field(default_factory=Usage)
    output: Message | None = None
    turn: int = 0
    conversation: Conversation = field(init=False)
    budget: RunBudget = field(init=False)
    guard: NoProgressGuard = field(init=False)

    def __post_init__(self) -> None:
        self.conversation = Conversation(
            session=self.session,
            system_prompt=self.config.system_prompt,
            steering_mode=self.config.steering_mode,
            follow_up_mode=self.config.follow_up_mode,
        )
        self.budget = RunBudget(
            max_turns=self.config.max_turns,
            max_tool_calls=self.config.max_tool_calls,
            max_seconds=self.config.max_seconds,
        )
        self.guard = NoProgressGuard(self.config.no_progress_repeat_limit)

    @property
    def is_active(self) -> bool:
        return self.status in (RunStatus.PENDING, RunStatus.RUNNING, RunStatus.CANCELLING)

    @property
    def steer_queue(self) -> MessageQueue:
        return self.conversation.steer_queue

    @property
    def follow_up_queue(self) -> MessageQueue:
        return self.conversation.follow_up_queue

    def steer(self, message: Message) -> None:
        if not self.is_active:
            raise RunClosedError(f"run {self.id} is {self.status.value}")
        self.conversation.steer(message)

    def follow_up(self, message: Message) -> None:
        if not self.is_active:
            raise RunClosedError(f"run {self.id} is {self.status.value}")
        self.conversation.follow_up(message)

    def cancel(self) -> None:
        self.cancel_event.set()
        if self.status is RunStatus.RUNNING:
            self.status = RunStatus.CANCELLING

    @property
    def messages(self) -> tuple[Message, ...]:
        return self.conversation.snapshot()

    def begin_turn(self) -> RunStopReason | None:
        reason = self.budget.begin_turn()
        if reason is not None:
            return reason
        self.turn = self.budget.turns
        self.conversation.drain_steering()
        return None

    def record_model_response(self, response: ModelResponse) -> None:
        self.usage = Usage(
            prompt_tokens=self.usage.prompt_tokens + response.usage.prompt_tokens,
            completion_tokens=self.usage.completion_tokens + response.usage.completion_tokens,
        )
        self.output = response.message
        self.conversation.append_assistant(response.message)

    def record_tool_results(
        self,
        calls: tuple[ToolCall, ...],
        results: tuple[ToolResult, ...],
    ) -> RunStopReason | None:
        self.conversation.append_tool_results(results)
        budget_reason = self.budget.record_tool_calls(len(results))
        if budget_reason is not None:
            return budget_reason
        if self.guard.observe(calls, results):
            return RunStopReason.NO_PROGRESS
        return None

    def reject_tool_calls(self, calls: tuple[ToolCall, ...], error: str) -> None:
        self.conversation.append_tool_results(
            tuple(
                ToolResult(call_id=call.id, ok=False, content="", error=error)
                for call in calls
            )
        )

    def drain_follow_up(self) -> tuple[Message, ...]:
        return self.conversation.drain_follow_up()

    def has_pending_input(self) -> bool:
        return self.conversation.has_pending_input()

    def complete_if_idle(self) -> RunResult | None:
        if self.status is not RunStatus.RUNNING:
            return None
        if self.conversation.has_pending_input():
            return None
        self.status = RunStatus.COMPLETED
        return RunResult(
            run_id=self.id,
            status=RunStatus.COMPLETED,
            output=self.output,
            usage=self.usage,
            stop_reason=RunStopReason.FINAL_ANSWER,
        )

    def fail(
        self,
        reason: RunStopReason,
        error: str,
        output: Message | None = None,
    ) -> RunResult:
        self.status = RunStatus.FAILED
        return RunResult(
            run_id=self.id,
            status=RunStatus.FAILED,
            output=output or self.output,
            usage=self.usage,
            error=error,
            stop_reason=reason,
        )

    def cancelled(self) -> RunResult:
        self.status = RunStatus.CANCELLED
        return RunResult(
            run_id=self.id,
            status=RunStatus.CANCELLED,
            usage=self.usage,
            stop_reason=RunStopReason.CANCELLED,
        )
