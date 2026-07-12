from pathlib import Path

from durableagent.skill_registry import SkillRegistry


_SKILL = """---
name: test-skill
description: "A test skill."
version: 1.0.0
metadata:
  hermes:
    tags: [test, demo]
---

# Test Skill

Overview here.
"""


def test_load_skill(tmp_path):
    skill_dir = tmp_path / "skills" / "test-skill"
    skill_dir.mkdir(parents=True)
    (skill_dir / "SKILL.md").write_text(_SKILL, encoding="utf-8")
    registry = SkillRegistry()
    registry.load(tmp_path / "skills")
    assert "test-skill" in registry.list()
    skill = registry.get("test-skill")
    assert skill.description == "A test skill."
    assert "test" in skill.tags


def test_find_by_tag(tmp_path):
    skill_dir = tmp_path / "skills" / "test-skill"
    skill_dir.mkdir(parents=True)
    (skill_dir / "SKILL.md").write_text(_SKILL, encoding="utf-8")
    registry = SkillRegistry()
    registry.load(tmp_path / "skills")
    found = registry.find_by_tag("demo")
    assert len(found) == 1
    assert found[0].name == "test-skill"


def test_export_names(tmp_path):
    skill_dir = tmp_path / "skills" / "test-skill"
    skill_dir.mkdir(parents=True)
    (skill_dir / "SKILL.md").write_text(_SKILL, encoding="utf-8")
    registry = SkillRegistry()
    registry.load(tmp_path / "skills")
    names = registry.export_names()
    assert names[0]["name"] == "test-skill"
    assert "demo" in names[0]["tags"]
