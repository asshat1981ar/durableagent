from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "src"))

from durableagent.state import StateStore


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Query DurableAgent reflections")
    parser.add_argument("--db", default="durableagent.db")
    sub = parser.add_subparsers(dest="cmd", required=True)

    list_p = sub.add_parser("list")
    list_p.add_argument("--trigger")

    search_p = sub.add_parser("search")
    search_p.add_argument("query")

    args = parser.parse_args(argv)
    store = StateStore(args.db)

    if args.cmd == "list":
        rows = store.list_reflections(trigger=args.trigger)
        for r in rows:
            print(f"{r['created']}: [{r['trigger']}] {r['lesson']}")
    elif args.cmd == "search":
        rows = store.list_reflections()
        for r in rows:
            if args.query.lower() in r["lesson"].lower() or args.query.lower() in r["trigger"].lower():
                print(f"{r['created']}: [{r['trigger']}] {r['lesson']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
