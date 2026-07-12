from durableagent.self_prompt import SelfPrompter
from durableagent.state import StateStore


def test_next_prompt_from_todo(tmp_path):
    store = StateStore(tmp_path / "db.sqlite")
    store.create_todo("Refactor state machine")
    prompter = SelfPrompter(store)
    prompt = prompter.next_prompt()
    assert prompt["item_type"] == "todo"
    assert "Refactor state machine" in prompt["content"]


def test_next_prompt_prefers_todo_over_fixme(tmp_path):
    store = StateStore(tmp_path / "db.sqlite")
    store.create_fixme("Bad thing")
    store.create_todo("Do thing")
    prompter = SelfPrompter(store)
    prompt = prompter.next_prompt()
    assert prompt["item_type"] == "todo"


def test_next_prompt_idle(tmp_path):
    store = StateStore(tmp_path / "db.sqlite")
    prompter = SelfPrompter(store)
    prompt = prompter.next_prompt()
    assert prompt["role"] == "system"
    assert "No pending work" in prompt["content"]
