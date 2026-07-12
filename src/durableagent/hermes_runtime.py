import json
from pathlib import Path
from typing import Any

from durableagent.mcp import MCPRegistry
from durableagent.tools import ToolRegistry


class HermesToolRunner:
    """Execute Hermes tools inside a real Hermes session via JSON bridge."""

    def __init__(
        self,
        request_dir: Path,
        result_dir: Path,
        mcp_registry: MCPRegistry | None = None,
    ):
        self.request_dir = request_dir
        self.result_dir = result_dir
        self.mcp_registry = mcp_registry
        self.request_dir.mkdir(parents=True, exist_ok=True)
        self.result_dir.mkdir(parents=True, exist_ok=True)

    def run(self, tool_name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        # For now, emit a request and wait for a bridge result file.
        req_path = self._write_request(tool_name, arguments)
        result = self._poll_result(req_path.name)
        if result is None:
            return {"ok": False, "error": "No bridge result available"}
        return result

    def _write_request(self, tool_name: str, arguments: dict[str, Any]) -> Path:
        from datetime import datetime, timezone

        ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
        req_path = self.request_dir / f"{tool_name}_{ts}.json"
        req_path.write_text(
            json.dumps({"tool": tool_name, "args": arguments}, indent=2),
            encoding="utf-8",
        )
        return req_path

    def _poll_result(self, _request_name: str, timeout: float = 5.0) -> dict[str, Any] | None:
        import time

        deadline = time.time() + timeout
        while time.time() < deadline:
            for result_path in sorted(self.result_dir.glob("*.json")):
                payload = json.loads(result_path.read_text(encoding="utf-8"))
                result_path.unlink()
                return payload
            time.sleep(0.1)
        return None


class HermesRuntime:
    """High-level wrapper that combines tool registry, MCP registry, and bridge."""

    def __init__(self, request_dir: Path, result_dir: Path, workspace: Path | None = None):
        self.tools = ToolRegistry()
        self.mcp = MCPRegistry()
        self.bridge = HermesToolRunner(request_dir, result_dir, self.mcp)
        self.workspace = workspace or Path.cwd()

    def execute(self, tool_name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        # If a registered MCP server exposes this tool, use the MCP client.
        mcp_server = self.mcp.find_server_for_tool(tool_name)
        if mcp_server:
            from durableagent.mcp_files_client import MCPFilesClient

            client = MCPFilesClient(self.workspace, mcp_server.command)
            with client:
                resp = client.call(tool_name, arguments)
                return {"ok": "error" not in resp, "result": client.extract_text(resp)}
        return self.bridge.run(tool_name, arguments)

    def register_mcp_files(self, command: list[str]) -> None:
        from durableagent.mcp import MCPServer

        self.mcp.register(
            MCPServer(
                "mcp-files",
                command=command,
                tools=["read_file", "write_file", "list_directory", "search_files"],
            )
        )