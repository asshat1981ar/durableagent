from durableagent.gated_executor import GatedExecutor
from durableagent.human_loop import HumanLoop
from durableagent.risk import RiskLevel


def test_safety_blocked():
    gate = HumanLoop(approver=lambda _: True)
    executor = GatedExecutor(
        gate=gate,
        runner=lambda t, a: "ok",
    ).with_safety(blocked={"rm"})
    result = executor.run("rm", {"path": "x"})
    assert result["status"] == "blocked"


def test_safety_allowlist():
    gate = HumanLoop(approver=lambda _: True)
    executor = GatedExecutor(
        gate=gate,
        runner=lambda t, a: "ok",
    ).with_safety(allowed={"read_file"})
    assert executor.run("read_file", {"path": "x"})["status"] == "done"
    assert executor.run("write_file", {"path": "x"})["status"] == "blocked"


def test_safety_medium_threshold():
    gate = HumanLoop(approver=lambda _: True)
    executor = GatedExecutor(
        gate=gate,
        runner=lambda t, a: "ok",
    ).with_safety(require_approval_above=RiskLevel.LOW)
    result = executor.run("terminal", {"command": "ls"})
    assert result["status"] == "blocked"
