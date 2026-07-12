import io

from durableagent.agent_registry import default_registry
from durableagent.human_agent_loop import HumanAgentLoop
from durableagent.human_repl import HumanREPL
from durableagent.logger import TurnLogger
from durableagent.state import StateStore


def test_human_repl_tick(tmp_path, monkeypatch):
    store = StateStore(tmp_path / "db.sqlite")
    logger = TurnLogger(tmp_path / "log.jsonl")
    store.create_todo("Do research")
    hal = HumanAgentLoop(store, logger, registry=default_registry())
    repl = HumanREPL(hal)
    inputs = ["/tick", "/quit"]
    monkeypatch.setattr("builtins.input", lambda _="": inputs.pop(0))
    f = io.StringIO()
    monkeypatch.setattr("sys.stdout", f)
    repl.run()
    output = f.getvalue()
    assert "State: plan" in output
    assert "agent: research-agent" in output


def test_human_repl_command(tmp_path, monkeypatch):
    store = StateStore(tmp_path / "db.sqlite")
    logger = TurnLogger(tmp_path / "log.jsonl")
    hal = HumanAgentLoop(store, logger)
    repl = HumanREPL(hal)
    inputs = ["/todo Test task", "/quit"]
    monkeypatch.setattr("builtins.input", lambda _="": inputs.pop(0))
    f = io.StringIO()
    monkeypatch.setattr("sys.stdout", f)
    repl.run()
    todos = store.list_todos()
    assert len(todos) == 1
    assert todos[0]["content"] == "Test task"
