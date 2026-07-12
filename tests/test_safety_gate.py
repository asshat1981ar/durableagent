from durableagent.risk import RiskLevel
from durableagent.safety_gate import SafetyGate


def test_blocked_tool():
    gate = SafetyGate(blocked={"rm"})
    result = gate.check("rm", {"path": "x"})
    assert result["allowed"] is False


def test_allowlist_blocks_unknown():
    gate = SafetyGate(allowed={"read_file"})
    result = gate.check("write_file", {"path": "x"})
    assert result["allowed"] is False


def test_allowlist_allows_known():
    gate = SafetyGate(allowed={"read_file"})
    result = gate.check("read_file", {"path": "x"})
    assert result["allowed"] is True


def test_high_risk_requires_approval():
    gate = SafetyGate()
    result = gate.check("write_file", {"path": "x"})
    assert result["allowed"] is False
    assert result["risk"] == RiskLevel.HIGH


def test_medium_risk_with_low_threshold():
    gate = SafetyGate(require_approval_above=RiskLevel.LOW)
    result = gate.check("terminal", {"command": "ls"})
    assert result["allowed"] is False
    assert result["risk"] == RiskLevel.MEDIUM
