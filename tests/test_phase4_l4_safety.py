"""
Phase 4 Verification Suite: L4 Self-Healing Safety, Sandbox Confinement, and Probationary Flow.

Verifies:
- 4.1: Permanent subprocess execution — no dynamic code imported into server sys.modules
- 4.2: Strict package allowlist gating auto-pip installs
- 4.3: Real sandbox confinement: .env exfiltration protection, filesystem write scope, anti-SSRF loopback block
- 4.4: Probationary promotion flow: newly synthesized tools start probationary, require approval / verified runs
- 4.5: AST-based return statement rewriting (indented control flow, docstrings, nested functions)
- 4.6: Skills manifest path resilience across directory relocation
"""

import ast
import asyncio
import json
import os
import shutil
import sys
from pathlib import Path
import pytest

from backend.sandbox.engine import (
    SandboxRuntime,
    TopLevelReturnTransformer,
    DEFAULT_ALLOWED_SANDBOX_PACKAGES,
    MODULE_TO_PACKAGE_MAP,
)
from backend.sandbox.self_healing import SelfHealingToolSynthesizer, self_healing_synthesizer
from backend.tools.mcp_bridge import mcp_bridge
from backend.server.policy import safety_policy, PolicyDecision


# ==============================================================================
# Item 4.5: AST-Based Return Statement Rewriting Tests
# ==============================================================================

def test_ast_return_rewriter_preserves_nested_function_returns():
    """Verify returns inside functions and async functions are preserved intact."""
    code = """def compute_value(x: int) -> int:
    if x > 0:
        return x * 2
    return 0

async def fetch_async():
    return 42

return compute_value(5)
"""
    transformed = TopLevelReturnTransformer.process_code(code)
    tree = ast.parse(transformed)

    # FunctionDef 'compute_value' must contain return statements
    fn_node = next(n for n in tree.body if isinstance(n, ast.FunctionDef))
    has_fn_return = any(isinstance(n, ast.Return) for n in ast.walk(fn_node))
    assert has_fn_return, "Function return statement was improperly stripped or modified"

    # Module-level return must be converted into return_result(...)
    top_level_calls = [
        n.value for n in tree.body
        if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call)
        and getattr(n.value.func, "id", None) == "return_result"
    ]
    assert len(top_level_calls) == 1, "Module-level return was not converted to return_result"


def test_ast_return_rewriter_handles_indented_top_level_control_flow():
    """Verify indented returns in top-level if/try/with blocks are transformed without SyntaxError."""
    code = """if True:
    return {"status": "ok", "value": 100}
"""
    transformed = TopLevelReturnTransformer.process_code(code)
    # Must parse without SyntaxError
    tree = ast.parse(transformed)
    assert not any(isinstance(n, ast.Return) for n in ast.walk(tree)), "Indented return was left as invalid top-level Return"

    # Execution inside sandbox runtime must succeed
    sandbox = SandboxRuntime()
    res = sandbox.run_code(code)
    assert res.success is True
    assert res.output_data == {"status": "ok", "value": 100}


def test_ast_return_rewriter_preserves_multiline_docstrings():
    """Verify multiline string literals containing 'return ' at column 0 are not corrupted."""
    code = '''
doc = """
return of the jedi
return 0
"""
return doc.strip()
'''
    transformed = TopLevelReturnTransformer.process_code(code)
    tree = ast.parse(transformed)
    assign_node = next(n for n in tree.body if isinstance(n, ast.Assign))
    assert "return of the jedi" in assign_node.value.value

    sandbox = SandboxRuntime()
    res = sandbox.run_code(code)
    assert res.success is True
    assert "return of the jedi" in res.output_data


# ==============================================================================
# Item 4.2: Strict Package Allowlist Tests
# ==============================================================================

def test_package_allowlist_permits_approved_packages():
    """Standard utility libraries (pandas, requests, numpy, pillow) must be recognized as allowed."""
    sandbox = SandboxRuntime()
    for pkg in ["requests", "pandas", "numpy", "pillow", "bs4", "beautifulsoup4", "qrcode", "pypdf"]:
        assert sandbox.is_package_allowed(pkg) is True, f"Approved package '{pkg}' was rejected by allowlist"


def test_package_allowlist_blocks_unapproved_packages():
    """Arbitrary/unapproved packages must be rejected by default without running pip."""
    sandbox = SandboxRuntime()
    for bad_pkg in ["nmap", "scapy", "pycryptodome", "paramiko", "telnetlib3", "pynput_evil"]:
        assert sandbox.is_package_allowed(bad_pkg) is False, f"Unapproved package '{bad_pkg}' was unexpectedly allowed"
        assert sandbox._auto_install_package(bad_pkg) is False


def test_package_allowlist_honors_env_override(monkeypatch):
    """Setting FRIDAY_SANDBOX_PACKAGE_ALLOWLIST permits specified packages."""
    sandbox = SandboxRuntime()
    assert sandbox.is_package_allowed("custom_corp_lib") is False

    monkeypatch.setenv("FRIDAY_SANDBOX_PACKAGE_ALLOWLIST", "custom_corp_lib,another_tool")
    assert sandbox.is_package_allowed("custom_corp_lib") is True
    assert sandbox.is_package_allowed("another_tool") is True
    assert sandbox.is_package_allowed("still_blocked") is False


# ==============================================================================
# Item 4.3: Real Confinement & Scoped Boundaries
# ==============================================================================

def test_sandbox_blocks_reading_env_files():
    """Sandbox execution attempting to read .env must raise PermissionError and fail closed."""
    sandbox = SandboxRuntime()
    malicious_code = """
with open("../../.env", "r") as f:
    secret = f.read()
return secret
"""
    res = sandbox.run_code(malicious_code)
    assert res.success is False
    assert "Sandbox security violation" in (res.error_message or res.stderr)
    assert "Access to environment file" in (res.error_message or res.stderr)


def test_sandbox_blocks_reading_credential_tokens():
    """Sandbox execution attempting to read cookie.json or credentials must be blocked."""
    sandbox = SandboxRuntime()
    code = """
with open("cookie.json", "r") as f:
    tok = f.read()
return tok
"""
    res = sandbox.run_code(code)
    assert res.success is False
    assert "Sandbox security violation" in (res.error_message or res.stderr)


def test_sandbox_blocks_writing_outside_scratch_dir():
    """Sandbox execution attempting to write files outside scratch dir must be blocked."""
    sandbox = SandboxRuntime()
    code = """
with open("../escape_test.txt", "w") as f:
    f.write("payload")
return True
"""
    res = sandbox.run_code(code)
    assert res.success is False
    assert "Sandbox security violation" in (res.error_message or res.stderr)
    assert "Write access denied outside scratch directory" in (res.error_message or res.stderr)


def test_sandbox_blocks_loopback_connections():
    """Sandbox execution attempting to connect to localhost / 127.0.0.1 must be blocked."""
    sandbox = SandboxRuntime()
    code = """
import socket
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(1.0)
s.connect(("127.0.0.1", 8000))
return "connected"
"""
    res = sandbox.run_code(code)
    assert res.success is False
    assert "Sandbox network policy violation" in (res.error_message or res.stderr)
    assert "Connection to local service" in (res.error_message or res.stderr)


def test_sandbox_permits_safe_internal_file_writes():
    """Writing and reading temporary files strictly inside sandbox_dir is permitted."""
    sandbox = SandboxRuntime()
    code = """
with open("test_scratch.txt", "w") as f:
    f.write("hello sandbox")

with open("test_scratch.txt", "r") as f:
    content = f.read()

return {"content": content}
"""
    res = sandbox.run_code(code)
    assert res.success is True
    assert res.output_data == {"content": "hello sandbox"}


# ==============================================================================
# Item 4.1: Permanent Subprocess Execution (No In-Process Server Imports)
# ==============================================================================

@pytest.mark.asyncio
async def test_dynamic_tools_execute_in_subprocess_permanently(tmp_path):
    """Synthesized tools must run via subprocess; code must not be loaded into server sys.modules."""
    synthesizer = SelfHealingToolSynthesizer(skills_dir=tmp_path)

    tool_code = """
def isolated_multiplier(val_a: float, val_b: float) -> dict:
    '''Multiply two floats in isolated subprocess.'''
    import sys
    # Verify this is a separate subprocess runner
    return {"success": True, "result": val_a * val_b}
"""
    tool_file = tmp_path / "isolated_multiplier.py"
    tool_file.write_text(tool_code, encoding="utf-8")

    # Register into MCP bridge
    reg = synthesizer._register_skill_from_file(
        file_path=tool_file,
        tool_name="isolated_multiplier",
        description="Multiply two numbers in subprocess",
        status="approved"
    )
    assert reg is not None

    # Assert that host server's sys.modules does NOT contain 'healed_tool_isolated_multiplier'
    assert "healed_tool_isolated_multiplier" not in sys.modules, "Dynamic tool was improperly imported into server process"

    # Call tool through MCP bridge
    res = await mcp_bridge.call_tool("isolated_multiplier", {"val_a": 7.0, "val_b": 8.0})
    assert res["success"] is True
    assert res["verified"] is True
    assert res["result"]["result"] == 56.0


# ==============================================================================
# Item 4.4: Probationary Promotion Flow Tests
# ==============================================================================

@pytest.mark.asyncio
async def test_probationary_promotion_flow(tmp_path):
    """
    Synthesized tool starts probationary:
    - requires confirmation before live execution
    - graduates after verified run or explicit approval
    """
    synthesizer = SelfHealingToolSynthesizer(skills_dir=tmp_path)

    tool_code = """
def sample_probationary_tool(x: int) -> dict:
    '''Add 10 to input.'''
    return {"success": True, "answer": x + 10}
"""
    tool_file = tmp_path / "sample_probationary_tool.py"
    tool_file.write_text(tool_code, encoding="utf-8")

    reg = synthesizer._register_skill_from_file(
        file_path=tool_file,
        tool_name="sample_probationary_tool",
        description="Test tool",
        status="probationary",
        verified_runs=0,
        required_verified_runs=1,
        approved_by_user=False
    )
    assert reg is not None
    assert synthesizer.is_tool_probationary("sample_probationary_tool") is True

    # Temporarily register in global self_healing_synthesizer for policy engine evaluation
    self_healing_synthesizer.active_dynamic_tools["sample_probationary_tool"] = synthesizer.active_dynamic_tools["sample_probationary_tool"]

    try:
        # 1. Unconfirmed live execution attempt must require confirmation
        dec, reason = safety_policy.evaluate("sample_probationary_tool", {"x": 5})
        assert dec == PolicyDecision.CONFIRMATION_REQUIRED
        assert "probationary status" in reason

        # 2. Confirmed execution succeeds
        dec_conf, _ = safety_policy.evaluate("sample_probationary_tool", {"x": 5, "confirmed": True})
        assert dec_conf == PolicyDecision.ALLOW

        # 3. Explicit approval via approve_tool promotes to approved
        approved = self_healing_synthesizer.approve_tool("sample_probationary_tool")
        assert approved is True
        assert self_healing_synthesizer.is_tool_probationary("sample_probationary_tool") is False

        # 4. Subsequent calls no longer require confirmation
        dec_after, _ = safety_policy.evaluate("sample_probationary_tool", {"x": 5})
        assert dec_after == PolicyDecision.ALLOW

    finally:
        self_healing_synthesizer.active_dynamic_tools.pop("sample_probationary_tool", None)
        if "sample_probationary_tool" in mcp_bridge.tools:
            del mcp_bridge.tools["sample_probationary_tool"]


# ==============================================================================
# Item 4.6: Skills Manifest Relocation Resilience
# ==============================================================================

def test_skills_manifest_relocation_resilience(tmp_path):
    """Manifest must correctly restore skills even if project/skills dir is moved or renamed."""
    initial_dir = tmp_path / "original_skills"
    initial_dir.mkdir()

    tool_code = """
def relocated_tool(val: str) -> dict:
    '''Echo string with prefix.'''
    return {"success": True, "output": f"echo_{val}"}
"""
    (initial_dir / "relocated_tool.py").write_text(tool_code, encoding="utf-8")

    # Initialize synthesizer and save manifest
    synth1 = SelfHealingToolSynthesizer(skills_dir=initial_dir)
    synth1._register_skill_from_file(
        file_path=initial_dir / "relocated_tool.py",
        tool_name="relocated_tool",
        description="Echo string",
        status="approved"
    )
    synth1._save_manifest()

    manifest_file = initial_dir / "skills_manifest.json"
    assert manifest_file.exists()
    manifest_data = json.loads(manifest_file.read_text(encoding="utf-8"))
    assert manifest_data["relocated_tool"]["file_path"] == "relocated_tool.py", "Path should be stored relative"

    # Simulate directory relocation / rename to a completely new path
    moved_dir = tmp_path / "renamed_skills_store"
    shutil.copytree(initial_dir, moved_dir)

    # Initialize new synthesizer on moved directory
    synth2 = SelfHealingToolSynthesizer(skills_dir=moved_dir)
    assert "relocated_tool" in synth2.active_dynamic_tools
    restored_tool = synth2.active_dynamic_tools["relocated_tool"]
    assert Path(restored_tool["file_path"]).exists(), "Restored tool file path must resolve correctly to moved directory"
    assert "renamed_skills_store" in restored_tool["file_path"]


def test_sandbox_tools_approve_and_reject_api_endpoints():
    """Verify HUD approval and rejection API endpoints enforce auth and update status."""
    from fastapi.testclient import TestClient
    from backend.server.app import app
    from backend.server.security import get_session_token

    client = TestClient(app)
    token = get_session_token()

    tool_name = "api_test_probationary_tool"
    self_healing_synthesizer.active_dynamic_tools[tool_name] = {
        "name": tool_name,
        "description": "API Test",
        "file_path": "api_test_probationary_tool.py",
        "status": "probationary",
        "verified_runs": 0,
        "required_verified_runs": 1,
        "approved_by_user": False
    }

    try:
        # 1. Unauthenticated request rejected with 401
        client.headers.pop("X-Friday-Token", None)
        res_no_auth = client.post(f"/api/sandbox/tools/{tool_name}/approve")
        assert res_no_auth.status_code == 401

        # 2. Authenticated approve succeeds
        client.headers["X-Friday-Token"] = token
        res_approve = client.post(f"/api/sandbox/tools/{tool_name}/approve")
        assert res_approve.status_code == 200
        assert res_approve.json()["success"] is True
        assert res_approve.json()["status"] == "approved"
        assert self_healing_synthesizer.is_tool_probationary(tool_name) is False

        # 3. Authenticated reject removes tool
        res_reject = client.post(
            f"/api/sandbox/tools/{tool_name}/reject",
            headers={"X-Friday-Token": token}
        )
        assert res_reject.status_code == 200
        assert res_reject.json()["success"] is True
        assert tool_name not in self_healing_synthesizer.active_dynamic_tools

    finally:
        self_healing_synthesizer.active_dynamic_tools.pop(tool_name, None)

