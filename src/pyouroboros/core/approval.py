"""Approval value objects.

The ApprovalService mechanism lives in runtime.approval_service.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from pyouroboros.core.ids import ApprovalId, RunId
from pyouroboros.core.message import ToolCall


class ApprovalAction(StrEnum):
    ALLOW = "allow"
    DENY = "deny"
    TIMEOUT = "timeout"


@dataclass(frozen=True, slots=True)
class ApprovalRequest:
    id: ApprovalId
    run_id: RunId
    tool_call: ToolCall
    reason: str
    options: tuple[str, ...] = ("allow", "deny")


@dataclass(frozen=True, slots=True)
class ApprovalDecision:
    request_id: ApprovalId
    action: ApprovalAction
    reason: str = ""
