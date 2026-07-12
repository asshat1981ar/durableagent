from durableagent.agent_registry import AgentRegistry
from durableagent.gated_executor import GatedExecutor
from durableagent.human_loop import HumanLoop
from durableagent.loop import AgentLoop
from durableagent.logger import TurnLogger
from durableagent.self_prompt import SelfPrompter
from durableagent.state import StateStore


class HumanAgentLoop:
    """Agent loop with human approval and specialized subagents."""

    def __init__(
        self,
        store: StateStore,
        logger: TurnLogger,
        *,
        gate: HumanLoop | None = None,
        executor: GatedExecutor | None = None,
        registry: AgentRegistry | None = None,
    ):
        self.loop = AgentLoop(store, logger)
        self.prompter = SelfPrompter(store)
        self.gate = gate or HumanLoop()
        self.registry = registry
        if executor is None:
            self.executor = GatedExecutor(
                gate=self.gate,
                runner=lambda tool, args: {
                    "status": "mock",
                    "tool": tool,
                    "args": args,
                },
            )
        else:
            self.executor = executor

    def tick(self) -> dict:
        prompt = self.prompter.next_prompt()
        state = self.loop.tick(prompt["content"])
        agent_name = None
        agent = None
        if self.registry:
            agent = self.registry.select(state, prompt.get("content", ""))
            agent_name = agent.name if agent else None
        return {
            "state": state,
            "prompt": prompt,
            "agent": agent_name,
        }

    def propose_tool(
        self,
        tool_name: str,
        arguments: dict,
        *,
        reason: str = "",
        proposed_agent: str | None = None,
    ) -> dict:
        return self.executor.run(
            tool_name,
            arguments,
            reason=reason,
            proposed_agent=proposed_agent,
        )

    def run_state_action(
        self,
        tool_name: str,
        arguments: dict,
        *,
        reason: str = "",
    ) -> dict:
        proposed_agent = None
        if self.registry:
            agent = self.registry.select(self.loop.state, "")
            proposed_agent = agent.name if agent else None
        return self.propose_tool(
            tool_name,
            arguments,
            reason=reason,
            proposed_agent=proposed_agent,
        )
