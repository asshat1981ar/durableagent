from pathlib import Path
from typing import Any

import typer

from durableagent.agent_registry import default_registry
from durableagent.human_agent_loop import HumanAgentLoop
from durableagent.human_repl import HumanREPL
from durableagent.loop import AgentLoop
from durableagent.logger import TurnLogger
from durableagent.repl import AgentCLI
from durableagent.scheduler import AutonomousTick
from durableagent.state import StateStore

app = typer.Typer()


@app.command()
def repl(workspace: str = ".") -> None:
    ws = Path(workspace)
    store = StateStore(ws / "durableagent.db")
    logger = TurnLogger(ws / "durableagent.jsonl")
    loop = AgentLoop(store, logger)
    AgentCLI(store, logger, loop).run()


@app.command()
def human_repl(workspace: str = ".") -> None:
    ws = Path(workspace)
    store = StateStore(ws / "durableagent.db")
    logger = TurnLogger(ws / "durableagent.jsonl")
    hal = HumanAgentLoop(store, logger, registry=default_registry())
    HumanREPL(hal).run()


@app.command()
def tick(workspace: str = ".") -> None:
    ws = Path(workspace)
    store = StateStore(ws / "durableagent.db")
    logger = TurnLogger(ws / "durableagent.jsonl")
    loop = AgentLoop(store, logger)
    result = AutonomousTick(store, loop).tick()
    print(result["content"])


def main() -> Any:
    return app()


if __name__ == "__main__":
    main()
