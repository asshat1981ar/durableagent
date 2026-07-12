from durableagent.state import StateStore


class SDLCWorkflow:
    """Generate todo backlog for a complete app feature."""

    STEPS = [
        "Discovery: read docs and write competitor analysis",
        "Design: create design.md and API contract",
        "Plan: break feature into bite-sized tasks",
        "Build: implement with TDD",
        "Test: unit and integration tests",
        "Review: code review and security scan",
        "Deploy: package and release",
    ]

    def __init__(self, store: StateStore):
        self.store = store

    def start(self, feature_title: str, feature_description: str) -> int:
        plan_id = self.store.create_plan(
            title=f"SDLC: {feature_title}",
            body=feature_description,
            source="user",
            priority="high",
        )
        for step in self.STEPS:
            self.store.create_todo(
                f"{step} for {feature_title}", plan_id=plan_id
            )
        return plan_id

    def list_steps(self) -> list[str]:
        return list(self.STEPS)
