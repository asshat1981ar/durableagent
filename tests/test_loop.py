from durableagent.loop import IDLE, PLAN, AgentLoop, RESEARCH
from durableagent.logger import TurnLogger
from durableagent.state import StateStore


def test_tick_sequence(tmp_path):
    store = StateStore(tmp_path / "db.sqlite")
    logger = TurnLogger(tmp_path / "log.jsonl")
    loop = AgentLoop(store, logger)
    assert loop.tick() == PLAN
    assert loop.tick() == RESEARCH
    assert loop.tick() == "act"
    assert loop.tick() == "verify"
    assert loop.tick() == "reflect"
    assert loop.tick() == "learn"
    assert loop.tick() == IDLE


def test_tick_records_turns(tmp_path):
    store = StateStore(tmp_path / "db.sqlite")
    logger = TurnLogger(tmp_path / "log.jsonl")
    loop = AgentLoop(store, logger)
    loop.tick("hello")
    loop.tick("world")
    lines = logger.read()
    assert len(lines) == 2
    assert lines[0]["turn"] == 1
    assert lines[1]["prompt"] == "world"
