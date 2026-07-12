from __future__ import annotations

from typing import Any, Callable

from durableagent.human_loop import HumanLoop
from durableagent.risk import RiskLevel


class GatedExecutor:
    """Executes tool calls only after safety gate and human approval for risky actions."""

    def __init__(
        self,
        *,
        gate: HumanLoop,
        runner: Callable[[str, dict[str, Any]], Any],
        safety_gate: Any | None = None,
    ):
        self.gate = gate
        self.runner = runner
        self.safety_gate = safety_gate
        self.history: list[dict] = []

    def run(
        self,
        tool_name: str,
        arguments: dict[str, Any],
        *,
        reason: str = "",
        proposed_agent: str | None = None,
    ) -> dict[str, Any]:
        # Safety/allowlist gate first.
        if self.safety_gate is not None:
            safety = self.safety_gate.check(tool_name, arguments)
            if not safety.get("allowed"):
                record = {
                    "tool": tool_name,
                    "args": arguments,
                    "approved": False,
                    "proposed_agent": proposed_agent,
                    "result": None,
                    "error": safety.get("reason"),
                }
                self.history.append(record)
                return {**record, "status": "blocked"}

        approved = self.gate.propose(
            tool_name,
            arguments,
            reason=reason,
            proposed_agent=proposed_agent,
        )
        record: dict[str, Any] = {
            "tool": tool_name,
            "args": arguments,
            "approved": approved,
            "proposed_agent": proposed_agent,
        }
        if not approved:
            record["result"] = None
            record["error"] = "Human rejected"
            self.history.append(record)
            return {**record, "status": "rejected"}
        try:
            result = self.runner(tool_name, arguments)
            record["result"] = result
            record["error"] = None
        except Exception as exc:  # noqa: BLE001
            record["result"] = None
            record["error"] = str(exc)
        self.history.append(record)
        return {**record, "status": "done"}

    def with_safety(
        self,
        allowed: set[str] | None = None,
        blocked: set[str] | None = None,
        require_approval_above: RiskLevel | None = None,
    ) -> "GatedExecutor":
        from durableagent.safety_gate import SafetyGate

        self.safety_gate = SafetyGate(
            allowed=allowed,
            blocked=blocked,
            require_approval_above=require_approval_above or RiskLevel.MEDIUM,
        )
        return self
