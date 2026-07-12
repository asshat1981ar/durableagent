from durableagent.loop import AgentLoop
from durableagent.logger import TurnLogger
from durableagent.self_prompt import SelfPrompter
from durableagent.state import StateStore


class AutonomousTick:
    """One background tick: read backlog, self-prompt, act."""

    def __init__(self, store: StateStore, loop: AgentLoop):
        self.store = store
        self.loop = loop
        self.prompter = SelfPrompter(store)

    def tick(self) -> dict:
        prompt = self.prompter.next_prompt()
        self.loop.tick(prompt["content"])
        return prompt
