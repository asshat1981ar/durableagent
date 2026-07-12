from durableagent.agent_registry import default_registry
from durableagent.human_agent_loop import HumanAgentLoop
from durableagent.human_loop import HumanLoop
from durableagent.logger import TurnLogger
from durableagent.state import StateStore


def test_human_loop_tick(tmp_path):
    store = StateStore(tmp_path / "db.sqlite")
    logger = TurnLogger(tmp_path / "log.jsonl")
    store.create_todo("Do research")
    hal = HumanAgentLoop(store, logger, registry=default_registry())
    result = hal.tick()
    assert result["state"] == "plan"
    assert result["agent"] == "research-agent"


def test_human_loop_gate(tmp_path):
    store = StateStore(tmp_path / "db.sqlite")
    logger = TurnLogger(tmp_path / "log.jsonl")
    gate = HumanLoop(approver=lambda _: False)
    hal = HumanAgentLoop(store, logger, gate=gate)
    result = hal.propose_tool("write_file", {"path": "x", "content": "y"})
    assert result["approved"] is False


def test_human_loop_state_action_selects_agent(tmp_path):
    store = StateStore(tmp_path / "db.sqlite")
    logger = TurnLogger(tmp_path / "log.jsonl")
    gate = HumanLoop(approver=lambda _: True)
    hal = HumanAgentLoop(store, logger, gate=gate, registry=default_registry())
    hal.tick()  # moves to plan
    result = hal.run_state_action("write_file", {"path": "x", "content": "y"})
    assert result["approved"] is True
    assert result["proposed_agent"] == "research-agent"


def test_human_loop_verify_state_selects_test_agent(tmp_path):
    store = StateStore(tmp_path / "db.sqlite")
    logger = TurnLogger(tmp_path / "log.jsonl")
    gate = HumanLoop(approver=lambda _: True)
    hal = HumanAgentLoop(store, logger, gate=gate, registry=default_registry())
    # advance to verify
    for _ in range(4):
        hal.tick()
    assert hal.loop.state == "verify"
    result = hal.run_state_action("terminal", {"command": "pytest"})
    assert result["proposed_agent"] == "test-agent"
