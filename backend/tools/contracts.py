"""
FRIDAY Semantic Tool Contracts
Defines environmental boundaries, risk levels, preconditions, expected effects,
and verification strategies for tools in the autonomous system.
"""

from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ActionEnvironment(str, Enum):
    DESKTOP_UI = "desktop_ui"
    BROWSER_DOM = "browser_dom"
    OS_SYSTEM = "os_system"
    FILESYSTEM = "filesystem"
    CODING = "coding"
    SYSTEM_CONTROL = "system_control"


class RiskLevel(str, Enum):
    SAFE = "safe"                          # Read-only or completely benign
    LOW_RISK = "low_risk"                  # Reversible state change (open app, focus window, scroll)
    REQUIRES_CONFIRMATION = "confirmation" # Destructive or irreversible (delete file, shutdown, kill process)
    BLOCKED = "blocked"                    # Forbidden entirely


class SemanticToolContract(BaseModel):
    """Metadata and contracts governing tool execution and safety."""
    name: str
    description: str
    environment: ActionEnvironment = ActionEnvironment.DESKTOP_UI
    risk_level: RiskLevel = RiskLevel.SAFE
    preconditions: List[str] = Field(default_factory=list)
    expected_effects: List[str] = Field(default_factory=list)
    idempotent: bool = False
    verification_strategy: str = Field(
        default="generic",
        description="Verification mode: 'dom', 'uia', 'visual', 'filesystem', 'exit_code', 'media'"
    )
    input_schema: Dict[str, Any] = Field(default_factory=dict)


# Default classification for standard tools
TOOL_CONTRACTS: Dict[str, SemanticToolContract] = {
    "browser_navigate": SemanticToolContract(
        name="browser_navigate",
        description="Navigate browser to a URL",
        environment=ActionEnvironment.BROWSER_DOM,
        risk_level=RiskLevel.SAFE,
        expected_effects=["URL changed", "DOM loaded"],
        verification_strategy="dom"
    ),
    "browser_click": SemanticToolContract(
        name="browser_click",
        description="Click interactive element in browser DOM",
        environment=ActionEnvironment.BROWSER_DOM,
        risk_level=RiskLevel.LOW_RISK,
        expected_effects=["Element clicked", "Page navigation or state change"],
        verification_strategy="dom"
    ),
    "browser_wait_media": SemanticToolContract(
        name="browser_wait_media",
        description="Wait for media playback in browser",
        environment=ActionEnvironment.BROWSER_DOM,
        risk_level=RiskLevel.SAFE,
        verification_strategy="media"
    ),
    "launch_app": SemanticToolContract(
        name="launch_app",
        description="Launch desktop application",
        environment=ActionEnvironment.DESKTOP_UI,
        risk_level=RiskLevel.LOW_RISK,
        expected_effects=["Target process spawned", "Window visible"],
        verification_strategy="uia"
    ),
    "click_ui_element_by_name": SemanticToolContract(
        name="click_ui_element_by_name",
        description="Click Windows UI control by accessibility name",
        environment=ActionEnvironment.DESKTOP_UI,
        risk_level=RiskLevel.LOW_RISK,
        verification_strategy="uia"
    ),
    "shutdown_system": SemanticToolContract(
        name="shutdown_system",
        description="Shut down the host operating system",
        environment=ActionEnvironment.SYSTEM_CONTROL,
        risk_level=RiskLevel.REQUIRES_CONFIRMATION,
        verification_strategy="exit_code"
    ),
    "restart_system": SemanticToolContract(
        name="restart_system",
        description="Restart the host operating system",
        environment=ActionEnvironment.SYSTEM_CONTROL,
        risk_level=RiskLevel.REQUIRES_CONFIRMATION,
        verification_strategy="exit_code"
    ),
    "delete_file": SemanticToolContract(
        name="delete_file",
        description="Permanently delete a file from disk",
        environment=ActionEnvironment.FILESYSTEM,
        risk_level=RiskLevel.REQUIRES_CONFIRMATION,
        verification_strategy="filesystem"
    ),
    "delete_directory": SemanticToolContract(
        name="delete_directory",
        description="Permanently delete a directory from disk",
        environment=ActionEnvironment.FILESYSTEM,
        risk_level=RiskLevel.REQUIRES_CONFIRMATION,
        verification_strategy="filesystem"
    ),
    "kill_process": SemanticToolContract(
        name="kill_process",
        description="Terminate a running process",
        environment=ActionEnvironment.OS_SYSTEM,
        risk_level=RiskLevel.REQUIRES_CONFIRMATION,
        verification_strategy="exit_code"
    )
}
