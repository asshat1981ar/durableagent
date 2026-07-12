from durableagent.loop import AgentLoop
from durableagent.logger import TurnLogger
from durableagent.scheduler import AutonomousTick
from durableagent.state import StateStore


def test_autonomous_tick(tmp_path):
    store = StateStore(tmp_path / "db.sqlite")
    logger = TurnLogger(tmp_path / "log.jsonl")
    loop = AgentLoop(store, logger)
    store.create_todo("Do thing")
    tick = AutonomousTick(store, loop)
    result = tick.tick()
    assert "Do thing" in result["content"]
    assert len(logger.read()) == 1
