from dataclasses import dataclass


@dataclass
class SpecializedAgent:
    name: str
    role: str
    instructions: str
    allowed_tools: list[str]
    max_depth: int = 1


class AgentRegistry:
    """Catalog of specialized subagents available to the human-in-the-loop loop."""

    def __init__(self):
        self._agents: dict[str, SpecializedAgent] = {}

    def register(self, agent: SpecializedAgent) -> None:
        self._agents[agent.name] = agent

    def get(self, name: str) -> SpecializedAgent:
        if name not in self._agents:
            raise KeyError(name)
        return self._agents[name]

    def select(self, state: str, task_hint: str = "") -> SpecializedAgent | None:
        hint = task_hint.lower()
        if "test" in hint or state == "verify":
            return self._agents.get("test-agent")
        if "deploy" in hint or state == "deploy":
            return self._agents.get("deploy-agent")
        if "review" in hint:
            return self._agents.get("review-agent")
        if any(word in hint for word in ("write", "implement", "build", "code", "fix")):
            return self._agents.get("code-agent")
        if "research" in hint or state in {"research", "plan"}:
            return self._agents.get("research-agent")
        return self._agents.get("code-agent")

    def list(self) -> list[str]:
        return sorted(self._agents.keys())


def default_registry() -> AgentRegistry:
    reg = AgentRegistry()
    reg.register(
        SpecializedAgent(
            name="research-agent",
            role="leaf",
            instructions="Gather context, read files, search history, and summarize findings. Do not write files or run mutating commands.",
            allowed_tools=["read_file", "search_files", "session_search", "terminal"],
        )
    )
    reg.register(
        SpecializedAgent(
            name="code-agent",
            role="leaf",
            instructions="Implement the task with TDD. Write tests first, then minimal code. Prefer patch over write_file. Ask human before broad refactors.",
            allowed_tools=["read_file", "write_file", "patch", "terminal"],
        )
    )
    reg.register(
        SpecializedAgent(
            name="test-agent",
            role="leaf",
            instructions="Write and run tests. Verify behavior with edge cases. Do not change implementation code unless tests prove a bug.",
            allowed_tools=["read_file", "write_file", "terminal"],
        )
    )
    reg.register(
        SpecializedAgent(
            name="review-agent",
            role="leaf",
            instructions="Review code for correctness, style, security, and tests. Produce a concise report with line references.",
            allowed_tools=["read_file", "search_files"],
        )
    )
    reg.register(
        SpecializedAgent(
            name="deploy-agent",
            role="leaf",
            instructions="Prepare and execute deployment steps. ALWAYS ask human approval before any command that affects production.",
            allowed_tools=["terminal", "process"],
        )
    )
    return reg
