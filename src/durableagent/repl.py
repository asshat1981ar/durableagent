from durableagent.loop import AgentLoop
from durableagent.logger import TurnLogger
from durableagent.self_prompt import SelfPrompter
from durableagent.state import StateStore


class AgentCLI:
    """Interactive REPL for DurableAgent."""

    def __init__(self, store: StateStore, logger: TurnLogger, loop: AgentLoop):
        self.store = store
        self.logger = logger
        self.loop = loop
        self.prompter = SelfPrompter(store)

    def run(self) -> None:
        print("DurableAgent ready. Type /help for commands, /quit to exit.")
        while True:
            try:
                user_input = input("\n> ")
            except EOFError:
                break
            stripped = user_input.strip()
            if stripped == "/quit":
                break
            if stripped == "/help":
                self._print_help()
                continue
            if stripped == "/next":
                print(self.prompter.next_prompt()["content"])
                continue
            self._handle(stripped)

    def _handle(self, text: str) -> None:
        from durableagent.commands import CommandHandler

        handler = CommandHandler(self.store)
        result = handler.handle(text)
        if result["type"] == "chat":
            print(f"[{self.loop.state}] understood: {result['content']}")
        else:
            print(f"[{result['type']}] stored id={result.get('id')}")
        self.loop.tick(text)

    def _print_help(self) -> None:
        print(
            "Commands:\n"
            "  /plan TITLE\\nBODY\n"
            "  /research TOPIC\n"
            "  /todo CONTENT\n"
            "  /fixme CONTENT\n"
            "  /goal TITLE\\nBODY\n"
            "  /next — show next self-prompt\n"
            "  /quit"
        )
