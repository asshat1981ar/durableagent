from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "src"))

from durableagent.agent_registry import default_registry
from durableagent.subagent import SubagentDispatcher


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Spawn a specialized DurableAgent subagent")
    parser.add_argument("goal")
    parser.add_argument("--agent", default="code-agent")
    parser.add_argument("--registry", help="Path to JSON file mapping tool names to Python callables")
    args = parser.parse_args(argv)

    registry = default_registry()
    dispatcher = SubagentDispatcher(registry=registry)
    agent = registry.get(args.agent)
    if not agent:
        print(f"Unknown agent: {args.agent}", file=sys.stderr)
        return 1
    job = dispatcher.spawn(agent, args.goal)
    print(f"Spawned {job.job_id}: {job.agent.name} -> {job.goal}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
