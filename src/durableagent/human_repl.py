from durableagent.human_agent_loop import HumanAgentLoop


class HumanREPL:
    """Human-gated interactive REPL for DurableAgent."""

    def __init__(self, hal: HumanAgentLoop):
        self.hal = hal

    def run(self) -> None:
        print("Human-in-the-loop DurableAgent. Type /help.")
        while True:
            try:
                user_input = input("\n> ")
            except EOFError:
                break
            stripped = user_input.strip()
            if stripped == "/quit":
                break
            if stripped == "/tick":
                result = self.hal.tick()
                print(
                    f"State: {result['state']}, agent: {result['agent']}, prompt: {result['prompt']['content'][:80]}"
                )
                continue
            if stripped == "/next":
                print(self.hal.prompter.next_prompt()["content"])
                continue
            if stripped == "/help":
                self._print_help()
                continue
            self._handle_command(stripped)

    def _handle_command(self, text: str) -> None:
        from durableagent.commands import CommandHandler

        handler = CommandHandler(self.hal.loop.store)
        out = handler.handle(text)
        print(f"[{out['type']}] stored id={out.get('id')}")
        self.hal.loop.tick(text)

    def _print_help(self) -> None:
        print(
            "Commands:\n"
            "  /plan TITLE\\nBODY\n"
            "  /research TOPIC\n"
            "  /todo CONTENT\n"
            "  /fixme CONTENT\n"
            "  /goal TITLE\\nBODY\n"
            "  /tick — advance loop and show proposed agent\n"
            "  /next — show next self-prompt\n"
            "  /help\n"
            "  /quit"
        )
