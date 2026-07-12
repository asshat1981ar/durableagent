from pathlib import Path

from durableagent.agent_registry import AgentRegistry, default_registry
from durableagent.gap_analyzer import SkillGapAnalyzer
from durableagent.human_agent_loop import HumanAgentLoop
from durableagent.logger import TurnLogger
from durableagent.state import StateStore
from durableagent.subagent import SubagentDispatcher
from durableagent.workflows import SDLCWorkflow


class ChimeraDriver:
    """DurableAgent driver specialized for Project Chimera, human-gated."""

    def __init__(
        self,
        workspace: Path,
        *,
        registry: AgentRegistry | None = None,
    ):
        self.workspace = workspace
        self.store = StateStore(workspace / "durableagent.db")
        self.logger = TurnLogger(workspace / "durableagent.jsonl")
        self.workflow = SDLCWorkflow(self.store)
        self.dispatcher = SubagentDispatcher()
        self.analyzer = SkillGapAnalyzer(self.store)
        self.loop = HumanAgentLoop(
            self.store,
            self.logger,
            registry=registry or default_registry(),
        )

    def goal(self, title: str, description: str) -> int:
        return self.workflow.start(title, description)

    def tick(self) -> dict:
        return self.loop.tick()

    def dispatch_research(self, topic: str) -> dict:
        # High-risk external action: route through human gate.
        result = self.loop.propose_tool(
            "delegate_task",
            {"goal": f"Research {topic} for Project Chimera"},
            reason=f"Parallel research on {topic}",
            proposed_agent="research-agent",
        )
        if not result["approved"]:
            return {"status": "rejected", "reason": "Human denied subagent spawn"}
        job = self.dispatcher.spawn(
            goal=f"Research {topic} for Project Chimera",
            context=f"Workspace: {self.workspace}",
        )
        return {"job_id": job.job_id, "status": job.status, "result": job.result}

    def analyze_skills(self, task: str, available: list[str]) -> list[dict]:
        return self.analyzer.analyze(task, available)
