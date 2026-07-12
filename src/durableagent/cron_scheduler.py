from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import uuid

from durableagent.state import StateStore


@dataclass
class ScheduledTick:
    schedule: str
    prompt: str
    job_id: str
    plan_id: int | None = None
    enabled: bool = True


class CronScheduler:
    """Persist background autonomous ticks and emit cron specs for Hermes."""

    def __init__(self, store: StateStore, workspace: Path):
        self.store = store
        self.workspace = workspace

    def schedule_tick(self, schedule: str, prompt: str) -> ScheduledTick:
        job_id = str(uuid.uuid4())
        self.store.save_cronjob(schedule, prompt, job_id)
        plan_id = self.store.create_plan(
            title=f"Scheduled tick: {schedule}",
            body=prompt,
            source="cron",
        )
        tick = ScheduledTick(schedule=schedule, prompt=prompt, job_id=job_id)
        tick.plan_id = plan_id
        return tick

    def list(self) -> list[dict]:
        return self.store.list_cronjobs()

    def create_cronjob_spec(self, tick: ScheduledTick, workspace: Path | None = None) -> dict:
        """Return a spec for the Hermes cronjob tool."""
        ws = workspace or self.workspace
        return {
            "name": f"durableagent-tick-{tick.job_id}",
            "schedule": tick.schedule,
            "prompt": (
                f"Run one autonomous tick for DurableAgent in {ws}. "
                "Use the durableagent tick command."
            ),
            "no_agent": True,
            "script": str(ws / "durableagent" / "scripts" / "autonomous_tick.sh"),
        }

    def mark_run(self, job_id: str) -> None:
        self.store.update_cronjob_last_run(job_id)
