from durableagent.risk import RiskLevel, classify_tool


class SafetyGate:
    """Block or require approval for tools outside an allowlist."""

    def __init__(
        self,
        allowed: set[str] | None = None,
        blocked: set[str] | None = None,
        require_approval_above: RiskLevel = RiskLevel.MEDIUM,
    ):
        self.allowed = allowed
        self.blocked = blocked or set()
        self.require_approval_above = require_approval_above

    def check(self, tool_name: str, arguments: dict) -> dict:
        if tool_name in self.blocked:
            return {
                "allowed": False,
                "reason": f"{tool_name} is explicitly blocked",
                "risk": RiskLevel.HIGH,
            }
        if self.allowed and tool_name not in self.allowed:
            return {
                "allowed": False,
                "reason": f"{tool_name} not in allowlist",
                "risk": RiskLevel.HIGH,
            }
        risk = classify_tool(tool_name, arguments)
        if risk.value == RiskLevel.HIGH.value or (
            self.require_approval_above.value != RiskLevel.HIGH.value
            and risk.value >= self.require_approval_above.value
        ):
            return {
                "allowed": False,
                "reason": f"{tool_name} requires human approval (risk={risk.value})",
                "risk": risk,
            }
        return {"allowed": True, "reason": "ok", "risk": risk}
