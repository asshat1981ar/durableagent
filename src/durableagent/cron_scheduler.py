from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from durableagent.state import StateStore


@dataclass
class ScheduledTick:
    schedule: str
    prompt: str
    enabled: bool = True


class CronScheduler:
    """Manage background autonomous ticks as cron-style scheduled jobs."""

    def __init__(self, store: StateStore, workspace: Path):
        self.store = store
        self.workspace = workspace

    def schedule_tick(self, schedule: str, prompt: str) -> int:
        now = datetime.now(timezone.utc).isoformat()
        with self.store.db_path as _:
            pass
        # Store as a plan/todo pair so it is durable and visible.
        plan_id = self.store.create_plan(
            title=f"Scheduled tick: {schedule}",
            body=prompt,
            source="cron",
        )
        return plan_id

    def create_cronjob_spec(self, schedule: str, workspace: Path | None = None) -> dict:
        """Return a spec for the Hermes cronjob tool."""
        ws = workspace or self.workspace
        return {
            "name": "durableagent-autonomous-tick",
            "schedule": schedule,
            "prompt": (
                f"Run one autonomous tick for DurableAgent in {ws}. "
                "Use the durableagent tick command."
            ),
            "no_agent": True,
            "script": str(ws / "durableagent" / "scripts" / "autonomous_tick.sh"),
        }
