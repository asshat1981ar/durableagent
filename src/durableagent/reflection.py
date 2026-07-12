from durableagent.state import StateStore


class ReflectionEngine:
    """Extract lessons from tool results and errors."""

    def __init__(self, store: StateStore):
        self.store = store

    def reflect(self, trigger: str, observation: str) -> dict:
        lesson = self._infer_lesson(observation)
        action = self._suggest_action(observation)
        reflection_id = self.store.record_reflection(trigger, observation, lesson, action)
        return {
            "id": reflection_id,
            "trigger": trigger,
            "lesson": lesson,
            "action": action,
        }

    def _infer_lesson(self, observation: str) -> str:
        low = observation.lower()
        if "permission denied" in low:
            return "Check file permissions before writes."
        if "not found" in low or "no such file" in low or "does not exist" in low:
            return "Verify paths and create directories proactively."
        if "timeout" in low or "timed out" in low:
            return "Long-running commands need background execution or increased timeout."
        if "module not found" in low or "modulenotfound" in low:
            return "Check PYTHONPATH and installed dependencies."
        if "keyerror" in low:
            return "Validate keys before dictionary access."
        return "Review output carefully before next action."

    def _suggest_action(self, observation: str) -> str:
        low = observation.lower()
        if "not found" in low or "no such file" in low:
            return "Run directory checks and mkdir -p before file operations."
        if "timeout" in low or "timed out" in low:
            return "Use background execution with process polling."
        return "Proceed with verification step."
