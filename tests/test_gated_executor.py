from durableagent.gated_executor import GatedExecutor
from durableagent.human_loop import HumanLoop


def test_low_risk_executes():
    def runner(tool, args):
        return "ok"

    gate = HumanLoop()
    executor = GatedExecutor(gate=gate, runner=runner)
    result = executor.run("read_file", {"path": "x"})
    assert result["approved"] is True
    assert result["result"] == "ok"
    assert result["error"] is None


def test_high_risk_rejected():
    def runner(tool, args):
        raise AssertionError("should not run")

    gate = HumanLoop(approver=lambda _: False)
    executor = GatedExecutor(gate=gate, runner=runner)
    result = executor.run("write_file", {"path": "x", "content": "y"})
    assert result["approved"] is False
    assert result["error"] == "Human rejected"


def test_approved_tool_runs():
    def runner(tool, args):
        return {"written": args["path"]}

    gate = HumanLoop(approver=lambda _: True)
    executor = GatedExecutor(gate=gate, runner=runner)
    result = executor.run(
        "write_file",
        {"path": "x", "content": "y"},
        reason="Initial config",
        proposed_agent="code-agent",
    )
    assert result["approved"] is True
    assert result["result"]["written"] == "x"
    assert result["proposed_agent"] == "code-agent"


def test_runner_error_recorded():
    def runner(tool, args):
        raise RuntimeError("boom")

    gate = HumanLoop(approver=lambda _: True)
    executor = GatedExecutor(gate=gate, runner=runner)
    result = executor.run("terminal", {"command": "ls"})
    assert result["approved"] is True
    assert result["error"] == "boom"
