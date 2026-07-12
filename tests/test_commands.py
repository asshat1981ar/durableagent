from durableagent.commands import CommandHandler
from durableagent.state import StateStore


def test_plan_command(tmp_path):
    store = StateStore(tmp_path / "db.sqlite")
    handler = CommandHandler(store)
    result = handler.handle("/plan Build durable agent\n- state machine\n- logger")
    assert result["type"] == "plan"
    assert "Build durable agent" in result["title"]
    plan = store.get_plan(result["id"])
    assert plan["source"] == "user"


def test_todo_command(tmp_path):
    store = StateStore(tmp_path / "db.sqlite")
    handler = CommandHandler(store)
    result = handler.handle("/todo Refactor state machine")
    assert result["type"] == "todo"
    todos = store.list_todos()
    assert todos[0]["content"] == "Refactor state machine"


def test_chat_fallback(tmp_path):
    store = StateStore(tmp_path / "db.sqlite")
    handler = CommandHandler(store)
    result = handler.handle("hello")
    assert result["type"] == "chat"
    assert result["content"] == "hello"
