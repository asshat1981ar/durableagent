from typing import Any, Callable

from durableagent.human_loop import HumanLoop


class GatedExecutor:
    """Executes tool calls only after human approval for risky actions."""

    def __init__(
        self,
        *,
        gate: HumanLoop,
        runner: Callable[[str, dict[str, Any]], Any],
    ):
        self.gate = gate
        self.runner = runner
        self.history: list[dict] = []

    def run(
        self,
        tool_name: str,
        arguments: dict[str, Any],
        *,
        reason: str = "",
        proposed_agent: str | None = None,
    ) -> dict[str, Any]:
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
            return record
        try:
            result = self.runner(tool_name, arguments)
            record["result"] = result
            record["error"] = None
        except Exception as exc:  # noqa: BLE001
            record["result"] = None
            record["error"] = str(exc)
        self.history.append(record)
        return record
