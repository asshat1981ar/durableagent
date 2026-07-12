import io
from pathlib import Path

from durableagent.repl import AgentCLI
from durableagent.loop import AgentLoop
from durableagent.logger import TurnLogger
from durableagent.state import StateStore


def test_repl_handles_command(tmp_path, monkeypatch):
    store = StateStore(tmp_path / "db.sqlite")
    logger = TurnLogger(tmp_path / "log.jsonl")
    loop = AgentLoop(store, logger)
    cli = AgentCLI(store, logger, loop)
    inputs = ["/todo Test task", "/quit"]
    monkeypatch.setattr("builtins.input", lambda _="": inputs.pop(0))
    f = io.StringIO()
    monkeypatch.setattr("sys.stdout", f)
    cli.run()
    output = f.getvalue()
    assert "stored id=" in output
    todos = store.list_todos()
    assert len(todos) == 1
    assert todos[0]["content"] == "Test task"
