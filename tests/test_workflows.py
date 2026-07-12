from durableagent.state import StateStore
from durableagent.workflows import SDLCWorkflow


def test_sdlc_creates_todos(tmp_path):
    store = StateStore(tmp_path / "db.sqlite")
    wf = SDLCWorkflow(store)
    plan_id = wf.start("Login flow", "Add email/password login")
    todos = store.list_todos(plan_id=plan_id)
    assert len(todos) == 7
    assert any("Discovery" in t["content"] for t in todos)


def test_sdlc_steps_count():
    assert len(SDLCWorkflow.STEPS) == 7
