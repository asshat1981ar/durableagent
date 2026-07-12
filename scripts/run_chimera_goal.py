#!/usr/bin/env python3
import sys
from pathlib import Path

from durableagent.chimera_driver import ChimeraDriver


def main() -> None:
    ws = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    title = sys.argv[2] if len(sys.argv) > 2 else "Improve Project Chimera"
    desc = sys.argv[3] if len(sys.argv) > 3 else "No description provided"
    driver = ChimeraDriver(ws)
    plan_id = driver.goal(title, desc)
    print(f"Created plan {plan_id} in {ws / 'durableagent.db'}")


if __name__ == "__main__":
    main()
