from durableagent.research import ResearchSession
from durableagent.state import StateStore


def test_user_story_extraction(tmp_path):
    store = StateStore(tmp_path / "db.sqlite")
    doc = tmp_path / "requirements.md"
    doc.write_text("- As a user, I want login\n- As a user, I want logout")
    session = ResearchSession(store, tmp_path / "research")
    stories = session.extract_user_stories(doc)
    assert len(stories) == 2
    assert "login" in stories[0]


def test_competitor_analysis_creates_plan(tmp_path):
    store = StateStore(tmp_path / "db.sqlite")
    session = ResearchSession(store, tmp_path / "research")
    path = session.record_competitor_analysis(
        "RivalApp", {"features": "AI chat", "pricing": "Free"}
    )
    assert path.exists()
    plans = [store.get_plan(i + 1) for i in range(len(store.list_todos()))]
    # The plan was created during record; at least one should exist via row id 1
    plan = store.get_plan(1)
    assert "RivalApp" in plan["title"]
