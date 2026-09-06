"""
Tests for Semantic Tool Contracts and Failure Taxonomy subsystems.
Validates 20-category failure taxonomy, recovery progression, and pre-execution contract checks.
"""

import os
import tempfile
import pytest
from backend.agent.taxonomy import (
    FailureType,
    FailureDiagnosis,
    RecoveryPolicy,
    classify_failure
)
from backend.agent.contracts import (
    ActionEnvironment,
    RiskLevel,
    VerificationStrategy,
    SemanticToolContract,
    ToolContractRegistry,
    tool_contract_registry
)


def test_failure_taxonomy_classification():
    """Verify various error signatures are classified into their authoritative FailureTypes."""
    diag_cancel = classify_failure("User voice barge-in interrupted execution")
    assert diag_cancel.failure_type == FailureType.USER_CANCELLED
    assert diag_cancel.can_retry is False

    diag_timeout = classify_failure("Navigation timed out after 30.0s")
    assert diag_timeout.failure_type == FailureType.TIMEOUT
    assert diag_timeout.can_retry is True

    diag_auth = classify_failure("HTTP 401 Unauthorized: API key missing or expired")
    assert diag_auth.failure_type == FailureType.AUTH_REQUIRED

    diag_perm = classify_failure("Permission denied: cannot write to C:\\Windows\\System32")
    assert diag_perm.failure_type == FailureType.PERMISSION_DENIED
    assert diag_perm.can_retry is False

    diag_elem = classify_failure("Element not found: button#submit could not be located in DOM")
    assert diag_elem.failure_type == FailureType.ELEMENT_NOT_FOUND
    assert diag_elem.needs_reobservation is True

    diag_dep = classify_failure("No module named 'playwright'")
    assert diag_dep.failure_type == FailureType.DEPENDENCY_MISSING
    assert diag_dep.needs_capability_acquisition is True

    diag_input = classify_failure("Missing required argument: 'path'")
    assert diag_input.failure_type == FailureType.INVALID_INPUT

    diag_tool = classify_failure("No tool registered with name 'quantum_computer'")
    assert diag_tool.failure_type == FailureType.TOOL_NOT_FOUND


def test_recovery_policy_progression():
    """Verify strategy progression across retry attempts."""
    # Attempt 1: original error correction
    strat1 = RecoveryPolicy.determine_strategy(FailureType.ELEMENT_NOT_FOUND, attempt=1)
    assert strat1["can_retry"] is True
    assert strat1["strategy"] == "CORRECT_OBVIOUS_ERROR"
    assert strat1["needs_reobservation"] is True

    # Attempt 2: alternative strategy
    strat2 = RecoveryPolicy.determine_strategy(FailureType.ELEMENT_NOT_FOUND, attempt=2)
    assert strat2["can_retry"] is True
    assert strat2["strategy"] == "ALTERNATIVE_STRATEGY"

    # Attempt 3: research / acquisition
    strat3 = RecoveryPolicy.determine_strategy(FailureType.ELEMENT_NOT_FOUND, attempt=3)
    assert strat3["can_retry"] is True
    assert strat3["strategy"] == "RESEARCH_AND_ACQUIRE"

    # Attempt 5: max attempts exceeded -> graceful failure
    strat5 = RecoveryPolicy.determine_strategy(FailureType.ELEMENT_NOT_FOUND, attempt=5)
    assert strat5["can_retry"] is False
    assert strat5["strategy"] == "FAIL_GRACEFUL"
    assert strat5["needs_human_escalation"] is True

    # Non-retryable safety or cancel
    strat_safety = RecoveryPolicy.determine_strategy(FailureType.SAFETY_BLOCKED, attempt=1)
    assert strat_safety["can_retry"] is False
    assert strat_safety["strategy"] == "ABORT_NON_RETRYABLE"


def test_semantic_tool_contract_parameters():
    """Verify tool parameter schema validation."""
    contract = SemanticToolContract(
        tool_name="test_tool",
        description="A test tool",
        environment=ActionEnvironment.FILESYSTEM,
        required_parameters=["path", "count"],
        parameter_schema={
            "path": {"type": "string"},
            "count": {"type": "integer"}
        }
    )

    # Missing required parameter
    ok, err = contract.validate_parameters({"path": "sample.txt"})
    assert ok is False
    assert "count" in err

    # Wrong type
    ok, err = contract.validate_parameters({"path": "sample.txt", "count": "five"})
    assert ok is False
    assert "integer" in err

    # Valid
    ok, err = contract.validate_parameters({"path": "sample.txt", "count": 5})
    assert ok is True
    assert err is None


def test_semantic_tool_contract_preconditions():
    """Verify precondition validation on filesystem existence."""
    contract = SemanticToolContract(
        tool_name="read_file",
        description="Reads a file",
        environment=ActionEnvironment.FILESYSTEM,
        required_parameters=["path"],
        preconditions={"file_exists": "path"}
    )

    # Non-existent file
    ok, err = contract.validate_preconditions({"path": "non_existent_file_xyz123.txt"}, None)
    assert ok is False
    assert "does not exist" in err

    # Existing file
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        tmp.write(b"hello world")
        tmp_path = tmp.name

    try:
        ok, err = contract.validate_preconditions({"path": tmp_path}, None)
        assert ok is True
        assert err is None
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


def test_tool_contract_registry():
    """Verify default contracts in registry and validate_tool_call method."""
    registry = ToolContractRegistry()

    # Verify standard tools registered
    assert registry.get("browser_navigate") is not None
    assert registry.get("shell_run") is not None
    assert registry.get("write_file") is not None

    # Filter by environment
    browser_tools = registry.list_by_environment(ActionEnvironment.BROWSER)
    assert len(browser_tools) >= 3
    tool_names = [t.tool_name for t in browser_tools]
    assert "browser_navigate" in tool_names
    assert "browser_click" in tool_names

    # Test tool call validation: unknown tool
    ok, err, failure_type = registry.validate_tool_call("unknown_tool_xyz", {})
    assert ok is False
    assert failure_type == FailureType.TOOL_NOT_FOUND

    # Test tool call validation: missing parameter
    ok, err, failure_type = registry.validate_tool_call("browser_navigate", {})
    assert ok is False
    assert failure_type == FailureType.INVALID_INPUT
    assert "url" in err

    # Test tool call validation: valid call
    ok, err, failure_type = registry.validate_tool_call("browser_navigate", {"url": "https://google.com"})
    assert ok is True
    assert err is None
    assert failure_type is None
