import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class TurnLogger:
    """Append-only JSONL log of every agent turn."""

    def __init__(self, log_path: Path | str = "durableagent.jsonl"):
        self.log_path = Path(log_path)
        self.log_path.parent.mkdir(parents=True, exist_ok=True)

    def record_turn(
        self,
        *,
        turn: int,
        prompt: str,
        tools: list[dict[str, Any]],
        results: list[Any],
        error: str | None,
    ) -> None:
        entry = {
            "turn": turn,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "prompt": prompt,
            "tools": tools,
            "results": results,
            "error": error,
        }
        with self.log_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    def read(self) -> list[dict[str, Any]]:
        if not self.log_path.exists():
            return []
        with self.log_path.open("r", encoding="utf-8") as f:
            return [json.loads(line) for line in f if line.strip()]
