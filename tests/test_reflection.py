from durableagent.reflection import ReflectionEngine
from durableagent.state import StateStore


def test_reflection_missing_file(tmp_path):
    store = StateStore(tmp_path / "db.sqlite")
    engine = ReflectionEngine(store)
    result = engine.reflect("read_file", "No such file or directory")
    assert "Verify paths" in result["lesson"]


def test_reflection_timeout(tmp_path):
    store = StateStore(tmp_path / "db.sqlite")
    engine = ReflectionEngine(store)
    result = engine.reflect("terminal", "Command timed out after 30s")
    assert "Long-running commands" in result["lesson"]
    assert "background execution" in result["action"]


def test_reflection_stored(tmp_path):
    store = StateStore(tmp_path / "db.sqlite")
    engine = ReflectionEngine(store)
    result = engine.reflect("test", "something happened")
    assert result["id"] > 0
