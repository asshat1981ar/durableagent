from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "src"))

from durableagent.gap_analyzer import SkillGapAnalyzer
from durableagent.skill_registry import SkillRegistry
from durableagent.state import StateStore


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run skill-gap analysis for a task")
    parser.add_argument("task")
    parser.add_argument("--db", default="durableagent.db")
    parser.add_argument("--skills", default=str(Path.home() / ".hermes" / "skills"))
    args = parser.parse_args(argv)

    store = StateStore(args.db)
    analyzer = SkillGapAnalyzer(store)
    reg = SkillRegistry()
    if Path(args.skills).exists():
        reg.load(args.skills)
    gaps = analyzer.analyze(args.task, reg.list())
    for g in gaps:
        print(f"- {g['keyword']}: {g['reason']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
