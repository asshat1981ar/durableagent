from durableagent.subagent import SubagentDispatcher


def test_spawn_subagent():
    dispatcher = SubagentDispatcher()
    job = dispatcher.spawn("Analyze competitors", "Project Chimera docs")
    assert job.status == "done"
    assert "MOCK RESULT" in job.result
    assert dispatcher.get(job.job_id) is job


def test_spawn_subagent_failure():
    def fail(_goal, _context):
        raise RuntimeError("boom")

    dispatcher = SubagentDispatcher(runner=fail)
    job = dispatcher.spawn("Bad task", "")
    assert job.status == "failed"
    assert "boom" in job.result
