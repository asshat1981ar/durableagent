import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from durableagent.tools import ToolRegistry


class HermesAdapter:
    """Emit tool-call requests as JSON; Hermes bridge consumes and replies."""

    def __init__(self, registry: ToolRegistry, request_dir: Path):
        self.registry = registry
        self.request_dir = request_dir
        self.request_dir.mkdir(parents=True, exist_ok=True)

    def request(self, tool_name: str, **kwargs: Any) -> Path:
        req_path = self.request_dir / f"{tool_name}_{self._now()}.json"
        payload = {"tool": tool_name, "args": kwargs}
        req_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return req_path

    def execute(self, tool_name: str, **kwargs: Any) -> dict[str, Any]:
        return {"tool": tool_name, "arguments": kwargs, "status": "recorded"}

    def _now(self) -> str:
        return datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
