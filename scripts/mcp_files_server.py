import json
import sys
from pathlib import Path


class FilesServer:
    """Minimal MCP-style file server over stdin/stdout JSON-RPC lines."""

    def __init__(self, root: Path = Path.cwd()):
        self.root = root.resolve()

    def handle(self, request: dict) -> dict:
        method = request.get("method")
        params = request.get("params", {})
        id_ = request.get("id")
        try:
            if method == "tools/list":
                result = {
                    "tools": [
                        {"name": "read_file", "description": "Read a file", "inputSchema": {"path": "string"}},
                        {"name": "write_file", "description": "Write a file", "inputSchema": {"path": "string", "content": "string"}},
                        {"name": "search_files", "description": "Search file contents", "inputSchema": {"pattern": "string"}},
                        {"name": "list_directory", "description": "List a directory", "inputSchema": {"path": "string"}},
                    ]
                }
            elif method == "tools/call":
                result = self._call(params)
            else:
                raise ValueError(f"Unknown method: {method}")
            return {"jsonrpc": "2.0", "id": id_, "result": result}
        except Exception as exc:
            return {"jsonrpc": "2.0", "id": id_, "error": {"message": str(exc)}}

    def _call(self, params: dict) -> dict:
        name = params.get("name")
        args = params.get("arguments", {})
        path = self._resolve(args.get("path", "."))
        if name == "read_file":
            return {"content": [{"type": "text", "text": path.read_text(encoding="utf-8")}]}
        if name == "write_file":
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(args.get("content", ""), encoding="utf-8")
            return {"content": [{"type": "text", "text": f"wrote {path}"}]}
        if name == "search_files":
            pattern = args.get("pattern", ".")
            matches = []
            for p in self.root.rglob("*"):
                if p.is_file() and pattern in p.read_text(encoding="utf-8", errors="ignore"):
                    matches.append(str(p))
            return {"content": [{"type": "text", "text": "\n".join(matches)}]}
        if name == "list_directory":
            entries = [str(p) for p in path.iterdir()]
            return {"content": [{"type": "text", "text": "\n".join(entries)}]}
        raise ValueError(f"Unknown tool: {name}")

    def _resolve(self, raw: str) -> Path:
        p = Path(raw)
        if not p.is_absolute():
            p = self.root / p
        resolved = p.resolve()
        if self.root not in resolved.parents and resolved != self.root:
            raise ValueError("Path outside root")
        return resolved

    def run(self):
        for line in sys.stdin:
            line = line.strip()
            if not line:
                continue
            request = json.loads(line)
            response = self.handle(request)
            sys.stdout.write(json.dumps(response) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    FilesServer().run()
