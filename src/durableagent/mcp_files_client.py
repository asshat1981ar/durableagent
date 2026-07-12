import json
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

from durableagent.mcp import MCPServer


class MCPFilesClient:
    """Client for the mcp-files JSON-RPC server."""

    def __init__(self, root: Path, command: list[str]):
        self.root = root
        self.command = command
        self.proc: subprocess.Popen | None = None
        self._id = 0

    def start(self) -> None:
        self.proc = subprocess.Popen(
            self.command,
            cwd=self.root,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
        )

    def stop(self) -> None:
        if self.proc:
            self.proc.stdin.close()
            self.proc.wait(timeout=5)
            self.proc = None

    def call(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        if self.proc is None or self.proc.stdin is None or self.proc.stdout is None:
            raise RuntimeError("MCP server not running")
        self._id += 1
        req = {
            "jsonrpc": "2.0",
            "method": "tools/call",
            "params": {"name": name, "arguments": arguments},
            "id": self._id,
        }
        self.proc.stdin.write(json.dumps(req) + "\n")
        self.proc.stdin.flush()
        line = self.proc.stdout.readline()
        if not line:
            raise RuntimeError("MCP server closed stdout")
        return json.loads(line)

    def extract_text(self, resp: dict[str, Any]) -> str:
        for item in resp.get("result", {}).get("content", []):
            if item.get("type") == "text":
                return item.get("text", "")
        return ""

    def __enter__(self):
        self.start()
        return self

    def __exit__(self, *_):
        self.stop()
        return False
