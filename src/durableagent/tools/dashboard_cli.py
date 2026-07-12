import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "src"))

from durableagent.state import StateStore


def _section(title: str, rows: list[dict], keys: list[str]) -> str:
    lines = [f"\n== {title} =="]
    for row in rows:
        line = " | ".join(f"{k}={row.get(k, '')}" for k in keys)
        lines.append(line)
    if not rows:
        lines.append("(none)")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Terminal dashboard for DurableAgent state")
    parser.add_argument("--db", default="durableagent.db")
    args = parser.parse_args(argv)

    store = StateStore(args.db)
    print(f"DurableAgent state: {store.db_path}")
    print(_section("Goals", store.list_goals(), ["id", "title", "status"]))
    print(_section("Plans", [store.get_plan(p["id"]) for p in store.list_plans()], ["id", "title", "status"]))
    print(_section("Todos", store.list_todos(), ["id", "content", "status"]))
    print(_section("Fixmes", store.list_fixmes(), ["id", "content", "status"]))
    print(_section("Reflections", store.list_reflections(), ["id", "trigger", "lesson"]))
    print(_section("Cronjobs", store.list_cronjobs(), ["id", "schedule", "last_run"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
