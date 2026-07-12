from durableagent.chimera_driver import ChimeraDriver
from durableagent.human_loop import HumanLoop


def _make_driver(tmp_path, approved: bool | None = None):
    if approved is None:
        gate = HumanLoop(approver=lambda _: True)
    else:
        gate = HumanLoop(approver=lambda _: approved)
    return ChimeraDriver(tmp_path), gate


def test_chimera_goal(tmp_path):
    driver = ChimeraDriver(tmp_path)
    plan_id = driver.goal("Fix audio", "Fix SoundEffects integration")
    plan = driver.store.get_plan(plan_id)
    assert "Fix audio" in plan["title"]
    todos = driver.store.list_todos(plan_id=plan_id)
    assert len(todos) == 7


def test_chimera_tick(tmp_path):
    driver = ChimeraDriver(tmp_path)
    driver.store.create_todo("Do research")
    result = driver.tick()
    assert result["state"] == "plan"
    assert result["agent"] == "research-agent"


def test_chimera_dispatch_research_approved(tmp_path):
    gate = HumanLoop(approver=lambda _: True)
    driver = ChimeraDriver(tmp_path)
    driver.loop.gate = gate
    driver.loop.executor.gate = gate
    result = driver.dispatch_research("competitors")
    assert result["status"] == "done"
    assert "Research competitors" in result["result"]


def test_chimera_dispatch_research_rejected(tmp_path):
    gate = HumanLoop(approver=lambda _: False)
    driver = ChimeraDriver(tmp_path)
    driver.loop.gate = gate
    driver.loop.executor.gate = gate
    result = driver.dispatch_research("competitors")
    assert result["status"] == "rejected"


def test_chimera_analyze_skills(tmp_path):
    driver = ChimeraDriver(tmp_path)
    gaps = driver.analyze_skills(
        "deploy to AWS Lambda", ["android", "github"]
    )
    assert any(g["keyword"] == "lambda" for g in gaps)
