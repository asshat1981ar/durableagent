from __future__ import annotations

from typing import Any


class MCPServer:
    """Minimal model-context-protocol server descriptor."""

    def __init__(
        self,
        name: str,
        command: str | list[str] | None = None,
        url: str | None = None,
        tools: list[str] | None = None,
    ):
        self.name = name
        self.command = command
        self.url = url
        self.tools = tools or []

    def to_config(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "command": self.command,
            "url": self.url,
            "tools": self.tools,
        }


class MCPRegistry:
    """Registry of available MCP servers."""

    def __init__(self):
        self._servers: dict[str, MCPServer] = {}

    def register(self, server: MCPServer) -> None:
        self._servers[server.name] = server

    def get(self, name: str) -> MCPServer:
        if name not in self._servers:
            raise KeyError(name)
        return self._servers[name]

    def list(self) -> list[str]:
        return sorted(self._servers.keys())

    def find_server_for_tool(self, tool_name: str) -> MCPServer | None:
        for server in self._servers.values():
            if tool_name in server.tools:
                return server
        return None

    def discover_from_skills(self, skill_dir: str) -> list[MCPServer]:
        """Stub: in the future, scan skill directories for MCP server definitions."""
        return []
