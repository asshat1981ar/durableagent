from durableagent.gap_analyzer import SkillGapAnalyzer
from durableagent.state import StateStore


def test_gap_detected(tmp_path):
    store = StateStore(tmp_path / "db.sqlite")
    analyzer = SkillGapAnalyzer(store)
    gaps = analyzer.analyze("deploy to AWS Lambda", ["github", "android"])
    assert any(g["keyword"] == "lambda" for g in gaps)
    fixmes = store.list_fixmes(status="open")
    assert any("lambda" in f["content"] for f in fixmes)


def test_existing_skill_no_gap(tmp_path):
    store = StateStore(tmp_path / "db.sqlite")
    analyzer = SkillGapAnalyzer(store)
    gaps = analyzer.analyze("fix Android Gradle build", ["android-gradle-troubleshooting"])
    assert not any(g["keyword"] == "gradle" for g in gaps)


def test_multi_keyword(tmp_path):
    store = StateStore(tmp_path / "db.sqlite")
    analyzer = SkillGapAnalyzer(store)
    gaps = analyzer.analyze("Add Room database migration", ["android"])
    keywords = {g["keyword"] for g in gaps}
    assert "room" in keywords
    assert "database" in keywords
