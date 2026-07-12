from durableagent.mcp import MCPRegistry, MCPServer


def test_mcp_registry():
    reg = MCPRegistry()
    reg.register(MCPServer("files", command="python -m mcp_server_files"))
    assert "files" in reg.list()
    server = reg.get("files")
    assert server.name == "files"
    assert server.command is not None


def test_mcp_config():
    server = MCPServer("web", url="http://localhost:8000/sse")
    assert server.to_config()["url"] == "http://localhost:8000/sse"
