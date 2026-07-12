from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "src"))

from durableagent.state import StateStore


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="CRUD DurableAgent todos")
    parser.add_argument("--db", default="durableagent.db")
    sub = parser.add_subparsers(dest="cmd", required=True)

    add_p = sub.add_parser("add")
    add_p.add_argument("text")
    add_p.add_argument("--plan", type=int)

    list_p = sub.add_parser("list")
    list_p.add_argument("--status")
    list_p.add_argument("--plan", type=int)

    done_p = sub.add_parser("done")
    done_p.add_argument("id", type=int)

    rm_p = sub.add_parser("rm")
    rm_p.add_argument("id", type=int)

    args = parser.parse_args(argv)
    store = StateStore(args.db)

    if args.cmd == "add":
        tid = store.create_todo(args.text, plan_id=args.plan)
        print(tid)
    elif args.cmd == "list":
        todos = store.list_todos(status=args.status, plan_id=args.plan)
        for t in todos:
            status = "x" if t["status"] == "done" else " "
            print(f"[{status}] {t['id']}: {t['content']}")
    elif args.cmd == "done":
        store.update_todo_status(args.id, "done")
        print(args.id)
    elif args.cmd == "rm":
        store.delete_todo(args.id)
        print(args.id)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
