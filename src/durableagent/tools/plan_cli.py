from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "src"))

from durableagent.state import StateStore


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Load a markdown plan as DurableAgent todos")
    parser.add_argument("plan_path")
    parser.add_argument("--db", default="durableagent.db")
    args = parser.parse_args(argv)

    store = StateStore(args.db)
    text = Path(args.plan_path).read_text(encoding="utf-8")

    # Use first H1 as plan title.
    title_match = re.search(r"^#\s+(.+)$", text, re.MULTILINE)
    title = title_match.group(1) if title_match else Path(args.plan_path).name
    plan_id = store.create_plan(title=title, body=text, source="plan-cli")

    count = 0
    for line in text.splitlines():
        m = re.match(r"^\s*[-*]\s*\[?\s*\]?\s*(.+)$", line)
        if m:
            store.create_todo(m.group(1).strip(), plan_id=plan_id)
            count += 1

    print(f"Created plan {plan_id} with {count} todos")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
