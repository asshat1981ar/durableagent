from durableagent.gap_filler import GapFiller
from durableagent.state import StateStore


def test_generate_skill(tmp_path):
    store = StateStore(tmp_path / "db.sqlite")
    filler = GapFiller(store, tmp_path / "skills")
    path = filler.generate_skill({"keyword": "lambda"})
    assert path.exists()
    text = path.read_text(encoding="utf-8")
    assert "lambda" in text
    assert "auto-lambda" in text


def test_generated_skill_records_fixme(tmp_path):
    store = StateStore(tmp_path / "db.sqlite")
    filler = GapFiller(store, tmp_path / "skills")
    filler.generate_skill({"keyword": "s3"})
    fixmes = store.list_fixmes()
    assert any("auto-s3" in f["content"] for f in fixmes)
