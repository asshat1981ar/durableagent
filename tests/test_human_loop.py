from durableagent.human_loop import HumanLoop


def test_low_risk_auto_approved():
    gate = HumanLoop()
    assert gate.propose("read_file", {"path": "x"})


def test_high_risk_requires_approval():
    calls = []

    def mock_approve(req):
        calls.append(req)
        return True

    gate = HumanLoop(approver=mock_approve, auto_approve_low=True)
    assert gate.propose(
        "write_file", {"path": "x", "content": "y"}, reason="Create config"
    )
    assert len(calls) == 1
    assert calls[0].tool_name == "write_file"
    assert calls[0].risk.value == "high"


def test_rejection_works():
    gate = HumanLoop(approver=lambda _: False)
    assert not gate.propose("terminal", {"command": "rm -rf /"})


def test_decision_recorded():
    gate = HumanLoop(approver=lambda _: True)
    gate.propose("patch", {"path": "x"}, reason="Fix bug")
    assert len(gate.decisions) == 1
    assert gate.decisions[0]["approved"] is True
    assert gate.decisions[0]["risk"] == "high"


def test_proposed_agent_passed():
    calls = []

    def mock_approve(req):
        calls.append(req)
        return True

    gate = HumanLoop(approver=mock_approve)
    gate.propose(
        "delegate_task",
        {"goal": "Research"},
        reason="Parallel research",
        proposed_agent="research-agent",
    )
    assert calls[0].proposed_agent == "research-agent"
