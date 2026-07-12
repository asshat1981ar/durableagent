from pathlib import Path

from durableagent.state import StateStore


class ResearchSession:
    """Collect research artifacts and store them durably."""

    def __init__(self, store: StateStore, output_dir: Path):
        self.store = store
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def record_competitor_analysis(self, name: str, notes: dict[str, str]) -> Path:
        path = self.output_dir / f"competitor-{name}.md"
        lines = [f"# {name} Competitor Analysis", ""]
        for k, v in notes.items():
            lines.append(f"## {k}\n{v}\n")
        path.write_text("\n".join(lines), encoding="utf-8")
        self.store.create_plan(
            title=f"Competitor analysis: {name}",
            body=path.read_text(encoding="utf-8"),
            source="research",
        )
        return path

    def extract_user_stories(self, doc_path: Path) -> list[str]:
        text = doc_path.read_text(encoding="utf-8")
        return [
            line.strip("- ")
            for line in text.splitlines()
            if line.strip().startswith("- As a")
        ]

    def record_user_stories(self, doc_path: Path) -> Path:
        stories = self.extract_user_stories(doc_path)
        path = self.output_dir / "user-stories.md"
        lines = ["# User Stories", ""]
        lines.extend(f"- {story}" for story in stories)
        path.write_text("\n".join(lines), encoding="utf-8")
        return path
