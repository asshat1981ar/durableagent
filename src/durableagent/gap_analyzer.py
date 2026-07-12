from durableagent.state import StateStore

_STOP_WORDS = {
    "the",
    "a",
    "an",
    "and",
    "for",
    "to",
    "in",
    "of",
    "with",
    "on",
    "at",
    "by",
    "as",
    "is",
    "it",
    "this",
    "that",
}


class SkillGapAnalyzer:
    """Detect missing skills/MCP tools for a given task."""

    def __init__(self, store: StateStore):
        self.store = store

    def analyze(
        self, task_description: str, available_skills: list[str]
    ) -> list[dict]:
        available = {s.lower() for s in available_skills}
        gaps = []
        for kw in self._extract_keywords(task_description):
            if kw not in available and not any(kw in s for s in available):
                gaps.append(
                    {"keyword": kw, "reason": f"No skill matches '{kw}'"}
                )
                self.store.create_fixme(
                    f"Skill gap: need capability for '{kw}'",
                    source="gap_analyzer",
                )
        return gaps

    def _extract_keywords(self, text: str) -> list[str]:
        words = []
        seen = set()
        for raw in text.lower().split():
            word = raw.strip(".,;:!?()[]{}\"'")
            if len(word) < 3 or word in _STOP_WORDS or not word.isalpha():
                continue
            if word not in seen:
                seen.add(word)
                words.append(word)
        return words
