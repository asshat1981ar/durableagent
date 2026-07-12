import pytest

from durableagent.logger import TurnLogger
from durableagent.state import StateStore


def test_create_and_get_plan(tmp_path):
    db = StateStore(tmp_path / "agent.db")
    plan_id = db.create_plan(
        title="Test plan", body="Do thing", source="user", priority="high"
    )
    plan = db.get_plan(plan_id)
    assert plan["title"] == "Test plan"
    assert plan["status"] == "pending"


def test_create_todo_and_list(tmp_path):
    db = StateStore(tmp_path / "agent.db")
    plan_id = db.create_plan(title="Plan", body="Body", source="user")
    todo_id = db.create_todo("Task 1", plan_id=plan_id)
    todos = db.list_todos(plan_id=plan_id)
    assert len(todos) == 1
    assert todos[0]["content"] == "Task 1"
    assert todos[0]["id"] == todo_id


def test_create_fixme_and_list(tmp_path):
    db = StateStore(tmp_path / "agent.db")
    db.create_fixme("Fix this", source="gap_analyzer")
    fixmes = db.list_fixmes(status="open")
    assert len(fixmes) == 1
    assert fixmes[0]["content"] == "Fix this"


def test_create_goal_and_list(tmp_path):
    db = StateStore(tmp_path / "agent.db")
    db.create_goal(title="G", body="Do big thing", priority="high")
    goals = db.list_goals(status="active")
    assert len(goals) == 1
    assert goals[0]["title"] == "G"


def test_log_turn(tmp_path):
    log = TurnLogger(tmp_path / "turns.jsonl")
    log.record_turn(
        turn=1,
        prompt="hello",
        tools=[{"tool": "read_file", "args": {"path": "x"}}],
        results=["ok"],
        error=None,
    )
    lines = log.read()
    assert len(lines) == 1
    assert lines[0]["turn"] == 1
