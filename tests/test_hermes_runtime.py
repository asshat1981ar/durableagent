import json
from pathlib import Path

from durableagent.hermes_runtime import HermesRuntime


def test_hermes_runtime_emits_request(tmp_path):
    req_dir = tmp_path / "requests"
    res_dir = tmp_path / "results"
    runtime = HermesRuntime(req_dir, res_dir)
    # Simulate bridge writing a result
    runtime.execute("read_file", {"path": "x"})
    requests = list(req_dir.glob("*.json"))
    assert len(requests) == 1
    payload = json.loads(requests[0].read_text())
    assert payload["tool"] == "read_file"


def test_hermes_runtime_reads_result(tmp_path):
    req_dir = tmp_path / "requests"
    res_dir = tmp_path / "results"
    runtime = HermesRuntime(req_dir, res_dir)
    runtime.execute("read_file", {"path": "x"})
    req_file = next(req_dir.glob("*.json"))
    result_path = res_dir / req_file.name
    result_path.write_text(json.dumps({"ok": True, "content": "hello"}))
    result = runtime.execute("read_file", {"path": "x"})
    # second call writes a new request; the first result still exists
    assert result["ok"] is True
    assert result["content"] == "hello"


def test_hermes_runtime_no_result(tmp_path):
    req_dir = tmp_path / "requests"
    res_dir = tmp_path / "results"
    runtime = HermesRuntime(req_dir, res_dir)
    result = runtime.execute("read_file", {"path": "missing"})
    assert result["ok"] is False
    assert "No bridge result" in result["error"]
