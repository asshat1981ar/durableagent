#!/usr/bin/env python3
"""
Hermes bridge for DurableAgent.

This script runs inside a Hermes session. It polls a requests directory,
executes the requested Hermes tools by shelling out to equivalent CLI
commands, and writes results back.

Real Hermes tool invocation inside a standalone Python process is not
available. This bridge reads JSON requests produced by DurableAgent and
forwards them to the surrounding Hermes agent (or stubs them for testing).
"""

import json
import subprocess
import time
from pathlib import Path


REQUESTS_DIR = Path(".durableagent/requests")
RESULTS_DIR = Path(".durableagent/results")


def execute_tool(req: dict) -> dict:
    tool = req["tool"]
    args = req.get("args", {})
    if tool == "read_file":
        path = Path(args["path"])
        return {
            "ok": path.exists(),
            "content": path.read_text(encoding="utf-8") if path.exists() else None,
        }
    if tool == "write_file":
        path = Path(args["path"])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(args.get("content", ""), encoding="utf-8")
        return {"ok": True, "path": str(path)}
    if tool == "terminal":
        result = subprocess.run(
            args["command"], shell=True, capture_output=True, text=True
        )
        return {
            "exit_code": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr,
        }
    if tool == "search_files":
        pattern = args.get("pattern", "")
        target = args.get("target", "content")
        return {"ok": False, "error": f"Stub: search_files {target} {pattern}"}
    return {"ok": False, "error": f"Unknown tool: {tool}"}


def main() -> None:
    REQUESTS_DIR.mkdir(parents=True, exist_ok=True)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    print("Bridge polling...")
    while True:
        for req_path in sorted(REQUESTS_DIR.glob("*.json")):
            req = json.loads(req_path.read_text(encoding="utf-8"))
            result = execute_tool(req)
            out_path = RESULTS_DIR / req_path.name
            out_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
            req_path.unlink()
        time.sleep(1)


if __name__ == "__main__":
    main()
