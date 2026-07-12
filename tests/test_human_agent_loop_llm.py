import pytest

from durableagent.human_agent_loop import HumanAgentLoop
from durableagent.llm import LLMRouter, MockLLMProvider
from durableagent.logger import TurnLogger
from durableagent.state import StateStore


@pytest.fixture
def hal(tmp_path):
    store = StateStore(tmp_path / "db.sqlite")
    logger = TurnLogger(tmp_path / "log.jsonl")
    return HumanAgentLoop(store, logger)


def test_tick_includes_reasoning(hal):
    result = hal.tick()
    assert "reasoning" in result


def test_reason_failure_signal(hal):
    assert "failure" in hal._reason("Something failed")


@pytest.mark.asyncio
async def test_reason_next_action(tmp_path):
    store = StateStore(tmp_path / "db.sqlite")
    logger = TurnLogger(tmp_path / "log.jsonl")
    llm = LLMRouter([MockLLMProvider({"deploy": '{"tool_name":"read_file","arguments":{},"reason":"inspect"}'})])
    hal = HumanAgentLoop(store, logger, llm=llm)
    result = await hal.reason_next_action("deploy app")
    assert result["parsed"] is not None
    assert result["parsed"]["tool_name"] == "read_file"