"""Typed hook contracts. HookBus lives in runtime.hook_bus."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from enum import StrEnum
from typing import Any

from pyouroboros.core.message import ToolCall
from pyouroboros.core.tool import ToolSpec


class HookPhase(StrEnum):
    BEFORE_MODEL_CALL = "before_model_call"
    AFTER_MODEL_CALL = "after_model_call"
    BEFORE_TOOL_CALL = "before_tool_call"
    AFTER_TOOL_CALL = "after_tool_call"


class ToolAction(StrEnum):
    ALLOW = "allow"
    DENY = "deny"
    ASK = "ask"


@dataclass(frozen=True, slots=True)
class ToolCallRequest:
    tool: ToolSpec
    call: ToolCall


@dataclass(frozen=True, slots=True)
class ToolGuardDecision:
    action: ToolAction
    reason: str = ""
    rule_id: str | None = None
    scope: str | None = None

HookHandler = Callable[[Any], Awaitable[Any] | Any]
