from durableagent.agent_registry import AgentRegistry
from durableagent.gated_executor import GatedExecutor
from durableagent.human_loop import HumanLoop
from durableagent.llm import LLMRouter, MockLLMProvider
from durableagent.loop import AgentLoop
from durableagent.logger import TurnLogger
import json
from durableagent.self_prompt import SelfPrompter
from durableagent.state import StateStore


class HumanAgentLoop:
    """Agent loop with human approval, specialized subagents, and optional LLM reasoning."""

    def __init__(
        self,
        store: StateStore,
        logger: TurnLogger,
        *,
        gate: HumanLoop | None = None,
        executor: GatedExecutor | None = None,
        registry: AgentRegistry | None = None,
        llm: LLMRouter | None = None,
    ):
        self.loop = AgentLoop(store, logger)
        self.prompter = SelfPrompter(store)
        self.gate = gate or HumanLoop()
        self.registry = registry
        self.llm = llm or LLMRouter([MockLLMProvider()])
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
        reasoning = self._reason(prompt["content"])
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
            "reasoning": reasoning,
        }

    async def reason_next_action(self, task: str) -> dict:
        """Ask the LLM to propose the next tool/action for a task."""
        system = (
            "You are a senior engineer. Given a task, propose a single next action "
            "as a JSON object with keys: tool_name, arguments, reason. "
            "Prefer read-only tools unless the task explicitly requires mutation."
        )
        response = await self.llm.complete(
            system,
            [{"role": "user", "content": task}],
            temperature=0.2,
        )
        text = response.get("text", "")
        try:
            parsed = json.loads(text)
            return {"raw": text, "parsed": parsed}
        except Exception:
            return {"raw": text, "parsed": None}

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

    def _reason(self, prompt: str) -> str:
        # Synchronous reasoning stub: route to a lightweight rule if no async runner.
        if "error" in prompt.lower() or "fail" in prompt.lower():
            return "Detected failure signal; suggest reflection then retry with safer tool."
        if "deploy" in prompt.lower() or "release" in prompt.lower():
            return "High-risk deployment context; require human approval."
        return "Proceed with next queued action."
