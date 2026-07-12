from __future__ import annotations

from typing import Any


class MCPServer:
    """Minimal model-context-protocol server descriptor."""

    def __init__(self, name: str, command: str | None = None, url: str | None = None):
        self.name = name
        self.command = command
        self.url = url

    def to_config(self) -> dict[str, Any]:
        return {"name": self.name, "command": self.command, "url": self.url}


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

    def discover_from_skills(self, skill_dir: str) -> list[MCPServer]:
        """Stub: in the future, scan skill directories for MCP server definitions."""
        return []
