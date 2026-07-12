from pathlib import Path

from durableagent.cron_scheduler import CronScheduler
from durableagent.state import StateStore


def test_schedule_tick_creates_plan(tmp_path):
    store = StateStore(tmp_path / "db.sqlite")
    scheduler = CronScheduler(store, tmp_path)
    tick = scheduler.schedule_tick("*/10 * * * *", "Process backlog")
    assert tick.job_id
    plan = store.get_plan(tick.plan_id)
    assert "Scheduled tick" in plan["title"]
    assert plan["source"] == "cron"
    jobs = scheduler.list()
    assert len(jobs) == 1
    assert jobs[0]["schedule"] == "*/10 * * * *"


def test_cronjob_spec(tmp_path):
    store = StateStore(tmp_path / "db.sqlite")
    scheduler = CronScheduler(store, tmp_path)
    tick = scheduler.schedule_tick("0 9 * * *", "Daily standup")
    spec = scheduler.create_cronjob_spec(tick, tmp_path / "durableagent")
    assert tick.job_id in spec["name"]
    assert spec["schedule"] == "0 9 * * *"
    assert spec["no_agent"] is True
    assert "tick" in spec["script"]


def test_mark_run(tmp_path):
    store = StateStore(tmp_path / "db.sqlite")
    scheduler = CronScheduler(store, tmp_path)
    tick = scheduler.schedule_tick("0 * * * *", "Hourly sync")
    scheduler.mark_run(tick.job_id)
    jobs = scheduler.list()
    assert jobs[0]["last_run"] is not None
