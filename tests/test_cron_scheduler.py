from pathlib import Path

from durableagent.cron_scheduler import CronScheduler
from durableagent.state import StateStore


def test_schedule_tick_creates_plan(tmp_path):
    store = StateStore(tmp_path / "db.sqlite")
    scheduler = CronScheduler(store, tmp_path)
    plan_id = scheduler.schedule_tick("*/10 * * * *", "Process backlog")
    plan = store.get_plan(plan_id)
    assert "Scheduled tick" in plan["title"]
    assert plan["source"] == "cron"


def test_cronjob_spec(tmp_path):
    store = StateStore(tmp_path / "db.sqlite")
    scheduler = CronScheduler(store, tmp_path)
    spec = scheduler.create_cronjob_spec("*/10 * * * *", tmp_path / "durableagent")
    assert spec["schedule"] == "*/10 * * * *"
    assert spec["no_agent"] is True
    assert "tick" in spec["script"]
