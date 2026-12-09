"""
FRIDAY Semantic Tool Contracts & Safety Precondition Registry
Defines deterministic schemas, environments, risk levels, and validation rules
for every tool the autonomous agent can invoke.
"""

import os
import logging
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple
from pydantic import BaseModel, Field

from backend.agent.taxonomy import FailureType

logger = logging.getLogger(__name__)


class ActionEnvironment(str, Enum):
    DESKTOP = "desktop"        # Windows GUI, UIA, PyAutoGUI
    BROWSER = "browser"        # Playwright, Chrome, Web DOM
    TERMINAL = "terminal"      # PowerShell, Bash, Command Line
    FILESYSTEM = "filesystem"  # Local disk, directory, file I/O
    API = "api"                # External REST, Webhooks, Cloud
    SYSTEM = "system"          # OS process control, volume, display


class RiskLevel(str, Enum):
    LOW = "LOW"                # Read-only or idempotent observation (e.g. screenshot, read file)
    MEDIUM = "MEDIUM"          # Reversible local changes (e.g. focus window, scroll, browse URL)
    HIGH = "HIGH"              # State modification (e.g. write file, kill process, execute command)
    CRITICAL = "CRITICAL"      # Irreversible or potentially destructive (e.g. delete file, wipe disk)


class VerificationStrategy(str, Enum):
    PREDICATE = "PREDICATE"              # Logical predicate against WorldState
    SCREENSHOT_DIFF = "SCREENSHOT_DIFF"  # Visual diff before and after action
    PROCESS_CHECK = "PROCESS_CHECK"      # Process running / PID / Window title
    DOM_CHECK = "DOM_CHECK"              # Browser element existence or URL match
    FILE_EXISTS = "FILE_EXISTS"          # File existence and non-empty check
    OUTPUT_CHECK = "OUTPUT_CHECK"        # Valid non-empty tool output payload
    NONE = "NONE"                        # Fire-and-forget or verified by return code


class SemanticToolContract(BaseModel):
    """
    Authoritative specification for an executable tool.
    Guarantees deterministic execution: LLM decides, Code verifies.
    """
    tool_name: str
    description: str
    environment: ActionEnvironment
    risk_level: RiskLevel = RiskLevel.LOW
    required_parameters: List[str] = Field(default_factory=list)
    parameter_schema: Dict[str, Any] = Field(default_factory=dict)
    preconditions: Dict[str, Any] = Field(default_factory=dict)
    expected_effects: Dict[str, Any] = Field(default_factory=dict)
    verification_strategies: List[VerificationStrategy] = Field(default_factory=list)
    timeout_seconds: float = 30.0
    is_reversible: bool = True
    retryable_failures: List[FailureType] = Field(default_factory=list)

    def validate_parameters(self, arguments: Dict[str, Any]) -> Tuple[bool, Optional[str]]:
        """Verifies that all required parameters are provided and non-empty."""
        for param in self.required_parameters:
            if param not in arguments or arguments[param] is None:
                return False, f"Missing required parameter '{param}' for tool '{self.tool_name}'."
            if isinstance(arguments[param], str) and arguments[param].strip() == "":
                return False, f"Required parameter '{param}' for tool '{self.tool_name}' cannot be empty."

        # Type checks if schema is defined
        for param, spec in self.parameter_schema.items():
            if param in arguments and arguments[param] is not None:
                expected_type = spec.get("type")
                val = arguments[param]
                if expected_type == "string" and not isinstance(val, str):
                    return False, f"Parameter '{param}' expected string, got {type(val).__name__}."
                elif expected_type == "integer" and not isinstance(val, int):
                    return False, f"Parameter '{param}' expected integer, got {type(val).__name__}."
                elif expected_type == "boolean" and not isinstance(val, bool):
                    return False, f"Parameter '{param}' expected boolean, got {type(val).__name__}."
                elif expected_type == "array" and not isinstance(val, list):
                    return False, f"Parameter '{param}' expected list/array, got {type(val).__name__}."

        return True, None

    def validate_preconditions(self, arguments: Dict[str, Any], world_state: Any) -> Tuple[bool, Optional[str]]:
        """
        Validates environment prerequisites before calling the tool.
        Prevents invoking desktop or browser tools when the target environment isn't ready.
        """
        if not self.preconditions:
            return True, None

        # Precondition: Process must be running
        if "process_running" in self.preconditions:
            target_proc = self.preconditions["process_running"].lower()
            if world_state and hasattr(world_state, "active_processes"):
                active_lower = [p.lower() for p in (world_state.active_processes or [])]
                if not any(target_proc in p for p in active_lower):
                    # Also check active window title
                    win_title = (getattr(world_state.active_window, "title", "") or "").lower() if hasattr(world_state, "active_window") and world_state.active_window else ""
                    if target_proc not in win_title:
                        return False, f"Precondition failed: Process '{target_proc}' is not currently running."

        # Precondition: Window must be active / visible
        if "window_visible" in self.preconditions:
            target_win = self.preconditions["window_visible"].lower()
            if world_state and hasattr(world_state, "active_window") and world_state.active_window:
                cur_title = (world_state.active_window.title or "").lower()
                if target_win not in cur_title:
                    return False, f"Precondition failed: Active window does not contain '{target_win}' (currently '{cur_title}')."

        # Precondition: File must exist on disk
        if "file_exists" in self.preconditions:
            param_key = self.preconditions["file_exists"]
            file_path = arguments.get(param_key)
            if file_path and not os.path.exists(str(file_path)):
                return False, f"Precondition failed: File '{file_path}' does not exist on disk."

        return True, None


class ToolContractRegistry:
    """Registry maintaining semantic tool contracts across the agent runtime."""

    def __init__(self):
        self._contracts: Dict[str, SemanticToolContract] = {}
        self._populate_defaults()

    def register(self, contract: SemanticToolContract) -> None:
        """Register a semantic tool contract."""
        self._contracts[contract.tool_name] = contract
        logger.debug(f"[ToolRegistry] Registered contract for tool: {contract.tool_name}")

    def get(self, tool_name: str, bridge: Optional[Any] = None) -> Optional[SemanticToolContract]:
        """Retrieve contract for a specific tool, dynamically resolving from catalog if needed."""
        if tool_name in self._contracts:
            return self._contracts.get(tool_name)

        # 1. Check tools/contracts.py
        try:
            from backend.tools.contracts import TOOL_CONTRACTS
            if tool_name in TOOL_CONTRACTS:
                tc = TOOL_CONTRACTS[tool_name]
                contract = SemanticToolContract(
                    tool_name=tc.name,
                    description=tc.description,
                    environment=ActionEnvironment.DESKTOP,
                    risk_level=RiskLevel.LOW,
                    required_parameters=[],
                    parameter_schema={},
                )
                self.register(contract)
                return contract
        except Exception:
            pass

        # 2. Check bridge tools (e.g. MCP bridge)
        try:
            from backend.tools.mcp_bridge import mcp_bridge
            active_bridge = bridge or mcp_bridge
            if active_bridge and hasattr(active_bridge, "tools") and tool_name in active_bridge.tools:
                tool_def = active_bridge.tools[tool_name]
                schema = getattr(tool_def, "input_schema", {}) or {}
                required = schema.get("required", []) if isinstance(schema, dict) else []
                props = schema.get("properties", {}) if isinstance(schema, dict) else {}
                contract = SemanticToolContract(
                    tool_name=tool_name,
                    description=getattr(tool_def, "description", "") or f"Tool {tool_name}",
                    environment=ActionEnvironment.DESKTOP,
                    risk_level=RiskLevel.LOW,
                    required_parameters=list(required),
                    parameter_schema=dict(props),
                )
                self.register(contract)
                return contract
        except Exception:
            pass

        return None

    def list_contracts(self) -> List[SemanticToolContract]:
        """List all registered contracts."""
        return list(self._contracts.values())

    def list_by_environment(self, environment: ActionEnvironment) -> List[SemanticToolContract]:
        """List contracts filtered by environment."""
        return [c for c in self._contracts.values() if c.environment == environment]

    def validate_tool_call(
        self,
        tool_name: str,
        arguments: Dict[str, Any],
        world_state: Any = None
    ) -> Tuple[bool, Optional[str], Optional[FailureType]]:
        """
        Comprehensive pre-execution validator:
        1. Checks tool contract exists
        2. Validates parameters & schema
        3. Validates environment preconditions
        """
        contract = self.get(tool_name)
        if not contract:
            # Tool not recognized in registry
            return False, f"Tool '{tool_name}' is not defined in the semantic tool registry.", FailureType.TOOL_NOT_FOUND

        param_valid, param_err = contract.validate_parameters(arguments)
        if not param_valid:
            return False, param_err, FailureType.INVALID_INPUT

        precond_valid, precond_err = contract.validate_preconditions(arguments, world_state)
        if not precond_valid:
            return False, precond_err, FailureType.PRECONDITION_FAILED

        return True, None, None

    def _populate_defaults(self) -> None:
        """Registers default contracts for FRIDAY's core tools."""
        # Browser tools
        self.register(SemanticToolContract(
            tool_name="browser_navigate",
            description="Navigates browser to specified URL",
            environment=ActionEnvironment.BROWSER,
            risk_level=RiskLevel.MEDIUM,
            required_parameters=["url"],
            parameter_schema={"url": {"type": "string"}},
            expected_effects={"browser_open": True},
            verification_strategies=[VerificationStrategy.DOM_CHECK, VerificationStrategy.OUTPUT_CHECK],
            timeout_seconds=30.0,
            retryable_failures=[FailureType.NETWORK_FAILURE, FailureType.TIMEOUT]
        ))

        self.register(SemanticToolContract(
            tool_name="browser_click",
            description="Clicks an element in the active web browser by selector or accessible name",
            environment=ActionEnvironment.BROWSER,
            risk_level=RiskLevel.MEDIUM,
            required_parameters=[],
            parameter_schema={"selector": {"type": "string"}, "text": {"type": "string"}},
            verification_strategies=[VerificationStrategy.DOM_CHECK],
            timeout_seconds=15.0,
            retryable_failures=[FailureType.ELEMENT_NOT_FOUND, FailureType.UI_CHANGED, FailureType.TIMEOUT]
        ))

        self.register(SemanticToolContract(
            tool_name="browser_type",
            description="Types text into an active browser element or input field",
            environment=ActionEnvironment.BROWSER,
            risk_level=RiskLevel.MEDIUM,
            required_parameters=["text"],
            parameter_schema={"text": {"type": "string"}, "selector": {"type": "string"}},
            verification_strategies=[VerificationStrategy.DOM_CHECK],
            timeout_seconds=15.0,
            retryable_failures=[FailureType.ELEMENT_NOT_FOUND, FailureType.TIMEOUT]
        ))

        self.register(SemanticToolContract(
            tool_name="browser_open",
            description="Launches or connects to a Playwright browser instance",
            environment=ActionEnvironment.BROWSER,
            risk_level=RiskLevel.LOW,
            required_parameters=[],
            expected_effects={"browser_open": True},
            verification_strategies=[VerificationStrategy.PROCESS_CHECK],
            timeout_seconds=20.0
        ))

        # Desktop GUI tools
        self.register(SemanticToolContract(
            tool_name="click_ui_element_by_name",
            description="Clicks a Windows desktop UI element using UI Automation accessible name",
            environment=ActionEnvironment.DESKTOP,
            risk_level=RiskLevel.MEDIUM,
            required_parameters=["name"],
            parameter_schema={"name": {"type": "string"}},
            verification_strategies=[VerificationStrategy.SCREENSHOT_DIFF, VerificationStrategy.OUTPUT_CHECK],
            timeout_seconds=10.0,
            retryable_failures=[FailureType.ELEMENT_NOT_FOUND, FailureType.UI_CHANGED]
        ))

        self.register(SemanticToolContract(
            tool_name="mouse_click",
            description="Moves cursor and clicks at current or specified screen coordinates",
            environment=ActionEnvironment.DESKTOP,
            risk_level=RiskLevel.MEDIUM,
            required_parameters=[],
            parameter_schema={"x": {"type": "integer"}, "y": {"type": "integer"}},
            verification_strategies=[VerificationStrategy.SCREENSHOT_DIFF],
            timeout_seconds=5.0
        ))

        self.register(SemanticToolContract(
            tool_name="launch_app",
            description="Launches an installed Windows desktop application",
            environment=ActionEnvironment.DESKTOP,
            risk_level=RiskLevel.MEDIUM,
            required_parameters=["app_name"],
            parameter_schema={"app_name": {"type": "string"}},
            expected_effects={"process_running": True},
            verification_strategies=[VerificationStrategy.PROCESS_CHECK],
            timeout_seconds=20.0,
            retryable_failures=[FailureType.APPLICATION_NOT_RUNNING, FailureType.TIMEOUT]
        ))

        self.register(SemanticToolContract(
            tool_name="focus_window",
            description="Brings target application window to the foreground",
            environment=ActionEnvironment.DESKTOP,
            risk_level=RiskLevel.LOW,
            required_parameters=[],
            parameter_schema={"window_title": {"type": "string"}, "title_keyword": {"type": "string"}, "app_name": {"type": "string"}},
            expected_effects={"window_visible": True},
            verification_strategies=[VerificationStrategy.PROCESS_CHECK],
            timeout_seconds=10.0,
            retryable_failures=[FailureType.APPLICATION_NOT_RUNNING]
        ))

        # Terminal & System
        self.register(SemanticToolContract(
            tool_name="shell_run",
            description="Executes a shell command in PowerShell or cmd",
            environment=ActionEnvironment.TERMINAL,
            risk_level=RiskLevel.HIGH,
            required_parameters=["command"],
            parameter_schema={"command": {"type": "string"}},
            verification_strategies=[VerificationStrategy.OUTPUT_CHECK],
            timeout_seconds=60.0,
            retryable_failures=[FailureType.TIMEOUT, FailureType.TOOL_BUG]
        ))

        self.register(SemanticToolContract(
            tool_name="run_shell_command",
            description="Executes a shell command in PowerShell or cmd",
            environment=ActionEnvironment.TERMINAL,
            risk_level=RiskLevel.HIGH,
            required_parameters=["command"],
            parameter_schema={"command": {"type": "string"}},
            verification_strategies=[VerificationStrategy.OUTPUT_CHECK],
            timeout_seconds=60.0,
            retryable_failures=[FailureType.TIMEOUT, FailureType.TOOL_BUG]
        ))

        # Filesystem
        self.register(SemanticToolContract(
            tool_name="read_file",
            description="Reads text content of a file on local filesystem",
            environment=ActionEnvironment.FILESYSTEM,
            risk_level=RiskLevel.LOW,
            required_parameters=["path"],
            parameter_schema={"path": {"type": "string"}},
            preconditions={"file_exists": "path"},
            verification_strategies=[VerificationStrategy.OUTPUT_CHECK],
            timeout_seconds=10.0,
            retryable_failures=[FailureType.PRECONDITION_FAILED]
        ))

        self.register(SemanticToolContract(
            tool_name="write_file",
            description="Writes text content to a local file",
            environment=ActionEnvironment.FILESYSTEM,
            risk_level=RiskLevel.HIGH,
            required_parameters=["path", "content"],
            parameter_schema={"path": {"type": "string"}, "content": {"type": "string"}},
            expected_effects={"file_exists": True},
            verification_strategies=[VerificationStrategy.FILE_EXISTS, VerificationStrategy.OUTPUT_CHECK],
            timeout_seconds=15.0
        ))

        self.register(SemanticToolContract(
            tool_name="delete_file",
            description="Deletes a file from the filesystem",
            environment=ActionEnvironment.FILESYSTEM,
            risk_level=RiskLevel.CRITICAL,
            required_parameters=["path"],
            parameter_schema={"path": {"type": "string"}},
            preconditions={"file_exists": "path"},
            is_reversible=False,
            verification_strategies=[VerificationStrategy.OUTPUT_CHECK],
            timeout_seconds=10.0
        ))


# Global default registry instance
tool_contract_registry = ToolContractRegistry()
