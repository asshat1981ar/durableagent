import uuid
from dataclasses import dataclass
from typing import Callable

from durableagent.risk import RiskLevel, classify_tool


@dataclass
class HumanDecisionRequest:
    request_id: str
    risk: RiskLevel
    tool_name: str
    arguments: dict
    reason: str
    proposed_agent: str | None = None


class HumanLoop:
    """Pause the agent loop and ask for human approval on risky actions."""

    def __init__(
        self,
        approver: Callable[[HumanDecisionRequest], bool] | None = None,
        *,
        auto_approve_low: bool = True,
    ):
        self.approver = approver or self._console_approver
        self.auto_approve_low = auto_approve_low
        self.pending: list[HumanDecisionRequest] = []
        self.decisions: list[dict] = []

    @staticmethod
    def _console_approver(request: HumanDecisionRequest) -> bool:
        print(f"\n[{request.risk.value.upper()}] Proposed action: {request.tool_name}")
        print(f"Arguments: {request.arguments}")
        print(f"Reason: {request.reason}")
        if request.proposed_agent:
            print(f"Specialized agent: {request.proposed_agent}")
        answer = input("Approve? [y/n/e(edit)] ").strip().lower()
        return answer.startswith("y")

    def propose(
        self,
        tool_name: str,
        arguments: dict,
        *,
        reason: str = "",
        proposed_agent: str | None = None,
    ) -> bool:
        risk = classify_tool(tool_name, arguments)
        if risk == RiskLevel.LOW and self.auto_approve_low:
            return True
        request = HumanDecisionRequest(
            request_id=str(uuid.uuid4())[:8],
            risk=risk,
            tool_name=tool_name,
            arguments=arguments,
            reason=reason,
            proposed_agent=proposed_agent,
        )
        self.pending.append(request)
        approved = self.approver(request)
        self.decisions.append(
            {
                "request_id": request.request_id,
                "tool_name": tool_name,
                "risk": risk.value,
                "approved": approved,
            }
        )
        return approved
