from durableagent.hermes_adapter import HermesAdapter
from durableagent.tools import ToolRegistry


def test_tool_registry():
    reg = ToolRegistry()
    reg.register("echo", lambda x: x)
    assert reg.call("echo", x="hi") == "hi"
    assert "echo" in reg.list()


def test_hermes_adapter_records_call(tmp_path):
    reg = ToolRegistry()
    adapter = HermesAdapter(reg, tmp_path / "requests")
    result = adapter.execute("read_file", path="x")
    assert result["tool"] == "read_file"


def test_hermes_adapter_writes_request(tmp_path):
    reg = ToolRegistry()
    req_dir = tmp_path / "requests"
    adapter = HermesAdapter(reg, req_dir)
    req_path = adapter.request("read_file", path="x")
    assert req_path.exists()
    assert req_dir in req_path.parents
    text = req_path.read_text(encoding="utf-8")
    assert "read_file" in text
    assert '"path": "x"' in text
