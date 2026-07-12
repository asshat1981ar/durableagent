import uuid
from dataclasses import dataclass, field
from typing import Any, Callable


@dataclass
class SubagentJob:
    job_id: str
    goal: str
    context: str
    status: str
    result: Any = field(default=None)


class SubagentDispatcher:
    """Queue and track subagent tasks."""

    def __init__(self, runner: Callable[[str, str], Any] | None = None):
        self.jobs: dict[str, SubagentJob] = {}
        self.runner = runner or self._mock_runner

    @staticmethod
    def _mock_runner(goal: str, context: str) -> str:
        return f"MOCK RESULT for: {goal}"

    def spawn(self, goal: str, context: str) -> SubagentJob:
        job_id = str(uuid.uuid4())[:8]
        job = SubagentJob(
            job_id=job_id, goal=goal, context=context, status="running"
        )
        self.jobs[job_id] = job
        try:
            job.result = self.runner(goal, context)
            job.status = "done"
        except Exception as exc:  # noqa: BLE001
            job.result = str(exc)
            job.status = "failed"
        return job

    def get(self, job_id: str) -> SubagentJob:
        return self.jobs[job_id]
