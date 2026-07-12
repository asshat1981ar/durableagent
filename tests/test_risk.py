from durableagent.risk import RiskLevel, classify_tool


def test_read_file_low():
    assert classify_tool("read_file", {"path": "x"}) == RiskLevel.LOW


def test_write_file_high():
    assert classify_tool("write_file", {"path": "x", "content": "y"}) == RiskLevel.HIGH


def test_terminal_pip_high():
    assert classify_tool("terminal", {"command": "pip install numpy"}) == RiskLevel.HIGH


def test_terminal_ls_medium():
    assert classify_tool("terminal", {"command": "ls -la"}) == RiskLevel.MEDIUM


def test_delegate_task_high():
    assert classify_tool("delegate_task", {"goal": "do thing"}) == RiskLevel.HIGH


def test_cronjob_high():
    assert classify_tool("cronjob", {"action": "create"}) == RiskLevel.HIGH


def test_dangerous_terminal_high():
    assert classify_tool("terminal", {"command": "rm -rf /"}) == RiskLevel.HIGH
