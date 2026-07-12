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
    "from",
    "up",
    "set",
    "write",
    "draft",
}

# Action verbs and generic words that are rarely skill names.
_GENERIC_VERBS = {
    "deploy",
    "write",
    "migrate",
    "investigate",
    "draft",
    "set",
    "build",
    "run",
    "create",
    "add",
    "fix",
    "test",
    "audit",
}

# Multi-word domain phrases worth detecting before single-word fallback.
_DOMAIN_PHRASES = [
    "ci/cd",
    "github actions",
    "google play",
    "jetpack compose",
    "ui test",
    "release notes",
    "git log",
    "lm-eval-harness",
    "model inference",
]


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
            if kw in _GENERIC_VERBS and kw not in available:
                # Skip raw generic verbs; rely on noun phrases instead.
                continue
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
        low = text.lower()
        seen = set()
        words: list[str] = []
        # Multi-word phrases first.
        for phrase in _DOMAIN_PHRASES:
            if phrase in low and phrase not in seen:
                seen.add(phrase)
                words.append(phrase.replace(" ", "-").replace("/", "-"))
        # Single words.
        for raw in low.split():
            word = raw.strip(".,;:!?()[]{}\"'")
            if len(word) < 3 or word in _STOP_WORDS or not word.isalpha():
                continue
            if word not in seen:
                seen.add(word)
                words.append(word)
        return words
