import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

from durableagent.mcp_files_client import MCPFilesClient


def test_mcp_files_client():
    tmp = Path(tempfile.mkdtemp(prefix="hermes-verify-mcp-client-"))
    try:
        script = Path("/mnt/sdcard/project-chimera-workspace/durableagent/scripts/mcp_files_server.py")
        with MCPFilesClient(tmp, [sys.executable, str(script)]) as client:
            (tmp / "hello.txt").write_text("world", encoding="utf-8")

            resp = client.call("read_file", {"path": "hello.txt"})
            assert client.extract_text(resp) == "world", resp

            resp = client.call("write_file", {"path": "out.txt", "content": "data"})
            assert "wrote" in client.extract_text(resp), resp
            assert (tmp / "out.txt").read_text() == "data"

            resp = client.call("list_directory", {"path": "."})
            assert "hello.txt" in client.extract_text(resp), resp

        print("PASS: MCPFilesClient against mcp-files server")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    test_mcp_files_client()
