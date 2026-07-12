from enum import Enum


class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


_READ_ONLY_TOOLS = {
    "read_file",
    "search_files",
    "session_search",
    "skills_list",
    "skill_view",
}

_WRITE_TOOLS = {
    "write_file",
    "patch",
    "terminal",
    "process",
}

_EXTERNAL_TOOLS = {
    "delegate_task",
    "cronjob",
    "send_message",
    "execute_code",
}


_DANGEROUS_PATTERNS = [
    "rm -rf /",
    "mkfs",
    "dd if=/dev/zero",
    "> /etc",
]

_WRITE_PATTERNS = [
    "git push",
    "deploy",
    "curl .* | sh",
    "pip install",
]


def classify_tool(tool_name: str, args: dict) -> RiskLevel:
    if tool_name in _READ_ONLY_TOOLS:
        return RiskLevel.LOW
    if tool_name == "terminal":
        cmd = args.get("command", "")
        low = cmd.lower()
        if any(dangerous in low for dangerous in _DANGEROUS_PATTERNS):
            return RiskLevel.HIGH
        if any(pattern in low for pattern in _WRITE_PATTERNS):
            return RiskLevel.HIGH
        return RiskLevel.MEDIUM
    if tool_name in _WRITE_TOOLS:
        return RiskLevel.HIGH
    if tool_name in _EXTERNAL_TOOLS:
        return RiskLevel.HIGH
    return RiskLevel.MEDIUM
