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
    ),
    "write_file": SemanticToolContract(
        name="write_file",
        description="Write or overwrite text content to a file",
        environment=ActionEnvironment.FILESYSTEM,
        risk_level=RiskLevel.REQUIRES_CONFIRMATION,
        verification_strategy="filesystem"
    ),
    "append_to_file": SemanticToolContract(
        name="append_to_file",
        description="Append content to a file",
        environment=ActionEnvironment.FILESYSTEM,
        risk_level=RiskLevel.LOW_RISK,
        verification_strategy="filesystem"
    ),
    "create_directory": SemanticToolContract(
        name="create_directory",
        description="Create directory on filesystem",
        environment=ActionEnvironment.FILESYSTEM,
        risk_level=RiskLevel.LOW_RISK,
        verification_strategy="filesystem"
    ),
    "move_file": SemanticToolContract(
        name="move_file",
        description="Move or rename a file",
        environment=ActionEnvironment.FILESYSTEM,
        risk_level=RiskLevel.LOW_RISK,
        verification_strategy="filesystem"
    ),
    "copy_file": SemanticToolContract(
        name="copy_file",
        description="Copy a file",
        environment=ActionEnvironment.FILESYSTEM,
        risk_level=RiskLevel.LOW_RISK,
        verification_strategy="filesystem"
    ),
    "focus_window": SemanticToolContract(
        name="focus_window",
        description="Bring application window to front",
        environment=ActionEnvironment.DESKTOP_UI,
        risk_level=RiskLevel.LOW_RISK,
        verification_strategy="uia"
    ),
    "launch_via_windows_search": SemanticToolContract(
        name="launch_via_windows_search",
        description="Search and launch application via Windows Start Search",
        environment=ActionEnvironment.DESKTOP_UI,
        risk_level=RiskLevel.LOW_RISK,
        verification_strategy="uia"
    ),
    "run_terminal_command": SemanticToolContract(
        name="run_terminal_command",
        description="Execute shell command in terminal",
        environment=ActionEnvironment.OS_SYSTEM,
        risk_level=RiskLevel.LOW_RISK,
        verification_strategy="exit_code"
    ),
    "execute_sandboxed_python": SemanticToolContract(
        name="execute_sandboxed_python",
        description="Execute Python code in isolated sandbox",
        environment=ActionEnvironment.CODING,
        risk_level=RiskLevel.REQUIRES_CONFIRMATION,
        verification_strategy="exit_code"
    ),
    "organize_directory_by_type": SemanticToolContract(
        name="organize_directory_by_type",
        description="Organize files in directory into categorized subfolders",
        environment=ActionEnvironment.FILESYSTEM,
        risk_level=RiskLevel.LOW_RISK,
        verification_strategy="filesystem"
    ),
    "create_calendar_event": SemanticToolContract(
        name="create_calendar_event",
        description="Schedule a new calendar event",
        environment=ActionEnvironment.OS_SYSTEM,
        risk_level=RiskLevel.LOW_RISK,
        verification_strategy="generic"
    ),
    "list_calendar_events": SemanticToolContract(
        name="list_calendar_events",
        description="List scheduled calendar events",
        environment=ActionEnvironment.OS_SYSTEM,
        risk_level=RiskLevel.LOW_RISK,
        verification_strategy="generic"
    ),
    "read_emails": SemanticToolContract(
        name="read_emails",
        description="Read inbox emails",
        environment=ActionEnvironment.OS_SYSTEM,
        risk_level=RiskLevel.LOW_RISK,
        verification_strategy="generic"
    ),
    "play_music": SemanticToolContract(
        name="play_music",
        description="Search and play music or playlist",
        environment=ActionEnvironment.DESKTOP_UI,
        risk_level=RiskLevel.LOW_RISK,
        verification_strategy="generic"
    ),
    "get_clipboard_history": SemanticToolContract(
        name="get_clipboard_history",
        description="Retrieve clipboard history",
        environment=ActionEnvironment.DESKTOP_UI,
        risk_level=RiskLevel.LOW_RISK,
        verification_strategy="generic"
    ),
    "set_system_theme": SemanticToolContract(
        name="set_system_theme",
        description="Switch Windows theme between dark and light mode",
        environment=ActionEnvironment.SYSTEM_CONTROL,
        risk_level=RiskLevel.LOW_RISK,
        verification_strategy="generic"
    ),
    "toggle_wifi": SemanticToolContract(
        name="toggle_wifi",
        description="Toggle or enable/disable Wi-Fi",
        environment=ActionEnvironment.SYSTEM_CONTROL,
        risk_level=RiskLevel.LOW_RISK,
        verification_strategy="generic"
    ),
    "inspect_screen_and_act": SemanticToolContract(
        name="inspect_screen_and_act",
        description="Multimodal screenshot perception and action chaining",
        environment=ActionEnvironment.DESKTOP_UI,
        risk_level=RiskLevel.LOW_RISK,
        verification_strategy="generic"
    )
}

