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
from durableagent.tools.dashboard_cli import main as dashboard_main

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


@app.command(name="dashboard")
def dashboard(workspace: str = ".") -> None:
    ws = Path(workspace)
    dashboard_main([str(ws / "durableagent.db")])


@app.command(name="reason")
def reason(task: str, workspace: str = ".") -> None:
    import asyncio

    ws = Path(workspace)
    store = StateStore(ws / "durableagent.db")
    logger = TurnLogger(ws / "durableagent.jsonl")
    hal = HumanAgentLoop(store, logger, registry=default_registry())
    result = asyncio.run(hal.reason_next_action(task))
    print(result)


def main() -> Any:
    return app()


if __name__ == "__main__":
    main()
