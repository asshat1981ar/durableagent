from durableagent.agent_registry import default_registry


def test_default_registry():
    reg = default_registry()
    assert "code-agent" in reg.list()
    assert "deploy-agent" in reg.list()


def test_select_by_state():
    reg = default_registry()
    assert reg.select("verify") is not None
    assert reg.select("research").name == "research-agent"


def test_select_by_task_hint():
    reg = default_registry()
    assert reg.select("plan", "write the login feature").name == "code-agent"
    assert reg.select("act", "deploy to production").name == "deploy-agent"
    assert reg.select("act", "run tests").name == "test-agent"


def test_get_agent():
    reg = default_registry()
    agent = reg.get("review-agent")
    assert agent.name == "review-agent"
    assert "read_file" in agent.allowed_tools
