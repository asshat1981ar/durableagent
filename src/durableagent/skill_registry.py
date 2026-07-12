from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml


class Skill:
    """Loaded Hermes skill."""

    def __init__(self, name: str, path: Path, frontmatter: dict, body: str):
        self.name = name
        self.path = path
        self.frontmatter = frontmatter
        self.body = body

    @property
    def description(self) -> str:
        return self.frontmatter.get("description", "")

    @property
    def tags(self) -> list[str]:
        meta = self.frontmatter.get("metadata", {})
        hermes = meta.get("hermes", {}) if isinstance(meta, dict) else {}
        return hermes.get("tags", [])


class SkillRegistry:
    """Load and query Hermes skills from a directory tree."""

    def __init__(self):
        self._skills: dict[str, Skill] = {}

    def load(self, skills_dir: Path) -> None:
        for skill_file in skills_dir.rglob("SKILL.md"):
            skill = self._parse(skill_file)
            if skill:
                self._skills[skill.name] = skill

    def _parse(self, path: Path) -> Skill | None:
        content = path.read_text(encoding="utf-8")
        if not content.startswith("---"):
            return None
        match = re.search(r"\n---\s*\n", content[3:])
        if not match:
            return None
        try:
            frontmatter = yaml.safe_load(content[3 : match.start() + 3])
        except yaml.YAMLError:
            return None
        if not isinstance(frontmatter, dict):
            return None
        body = content[match.end() + 3 :]
        name = frontmatter.get("name", path.parent.name)
        return Skill(name, path, frontmatter, body)

    def get(self, name: str) -> Skill:
        if name not in self._skills:
            raise KeyError(name)
        return self._skills[name]

    def list(self) -> list[str]:
        return sorted(self._skills.keys())

    def find_by_tag(self, tag: str) -> list[Skill]:
        return [s for s in self._skills.values() if tag in s.tags]

    def export_names(self) -> list[dict[str, Any]]:
        return [
            {"name": s.name, "description": s.description, "tags": s.tags}
            for s in self._skills.values()
        ]
