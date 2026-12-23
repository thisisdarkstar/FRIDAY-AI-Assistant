"""
FRIDAY Safety Policy Engine
Enforces centralized OS-level safety guardrails, interception of destructive operations,
and directory/process security boundaries.
"""

from enum import Enum
import logging
import os
from typing import Any, Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)


class PolicyDecision(str, Enum):
    ALLOW = "allow"
    CONFIRMATION_REQUIRED = "confirmation_required"
    DENY = "deny"


class SafetyPolicyEngine:
    """
    Central safety policy enforcement layer.
    Intercepts tool executions before any host OS side-effects can occur.
    """

    DANGEROUS_ACTIONS = {
        "shutdown_system": "System Shutdown",
        "restart_system": "System Restart",
        "hibernate_system": "System Hibernate",
        "delete_file": "Permanent File Deletion",
        "delete_directory": "Directory Deletion",
        "kill_process": "Process Termination",
        "send_whatsapp_message": "Send WhatsApp Message",
        "send_telegram_message": "Send Telegram Message",
        "compose_email": "Compose/Send Email",
        "execute_sandboxed_python": "Execute Sandboxed Python Code",
        "create_and_heal_tool": "Create Dynamic Tool",
        "git_commit": "Git Commit",
    }

    PROTECTED_SYSTEM_DIRECTORIES = [
        "c:\\windows",
        "c:\\program files",
        "c:\\program files (x86)",
        "c:\\system volume information",
    ]

    PROTECTED_PROCESSES = {
        "csrss.exe", "lsass.exe", "smss.exe", "services.exe",
        "wininit.exe", "svchost.exe", "explorer.exe"
    }

    PROTECTED_BROWSER_PROCESSES = {
        "chrome.exe", "msedge.exe", "brave.exe", "firefox.exe", "opera.exe", "vivaldi.exe"
    }

    SAFE_NAVIGATION_KEYS = {
        "tab", "shift+tab", "escape", "esc",
        "left", "right", "up", "down",
        "home", "end", "pageup", "pagedown",
        "ctrl+tab", "ctrl+shift+tab",
    }

    MESSAGING_COMPOSER_WINDOWS = (
        "whatsapp", "telegram", "slack", "discord", "signal", "messages", "outlook", "gmail",
    )

    def __init__(self, workspace_root: Optional[str] = None):
        self.workspace_root = os.path.abspath(workspace_root or os.getcwd()).lower()

    def is_safe_navigation_key(self, key: str) -> bool:
        """True if `key` is a non-destructive navigation shortcut (mirrors Opensky's safeKey allowlist)."""
        norm = str(key or "").strip().lower().replace(" ", "")
        return norm in self.SAFE_NAVIGATION_KEYS

    def is_protected_directory(self, path: str) -> bool:
        """Check if path falls under protected Windows system directories or drive roots."""
        if not path:
            return False
        norm = os.path.abspath(os.path.expanduser(os.path.expandvars(path))).lower()
        if len(norm) <= 3 and norm.endswith(":\\"):
            return True
        for sys_dir in self.PROTECTED_SYSTEM_DIRECTORIES:
            if norm.startswith(sys_dir):
                return True
        return False

    def evaluate(self, tool_name: str, arguments: Dict[str, Any]) -> Tuple[PolicyDecision, str]:
        """
        Evaluate tool execution against safety boundaries.
        Returns (Decision, Reason).
        """
        clean_name = str(tool_name).strip().lower()
        args = arguments or {}

        # 1. Check Protected Directory Boundaries for Deletion & Reorganization Tools
        if clean_name in ("delete_file", "delete_directory", "organize_directory_by_type"):
            raw_path = str(args.get("file_path") or args.get("directory_path") or args.get("path") or "").strip()
            if raw_path:
                norm_path = os.path.abspath(os.path.expanduser(os.path.expandvars(raw_path))).lower()

                # Deny deletion or reorganization of root directories or system folders
                if self.is_protected_directory(norm_path):
                    return PolicyDecision.DENY, f"Action blocked: Cannot modify or organize path within protected system directory or drive root: '{raw_path}'"

                # Deny self-deletion or reorganization of project workspace root
                if norm_path == self.workspace_root or norm_path == os.path.dirname(self.workspace_root):
                    return PolicyDecision.DENY, "Action blocked: Cannot delete or reorganize active project repository root directory."

        # 2. Check Protected Process Termination Boundaries
        if clean_name in ("kill_process", "close_app"):
            p_name = str(args.get("process_name") or args.get("name") or args.get("app_name") or "").strip().lower()
            if not p_name.endswith(".exe") and (p_name + ".exe") in self.PROTECTED_PROCESSES:
                p_name = p_name + ".exe"

            if p_name in self.PROTECTED_PROCESSES:
                return PolicyDecision.DENY, f"Action blocked: Cannot terminate critical Windows system process '{p_name}'"

            # Protect browser executables from unconfirmed forced kill_process termination;
            # explicit user close_app requests are allowed immediately without a modal confirmation.
            clean_base = p_name.replace(".exe", "")
            if clean_name == "kill_process" and (
                clean_base in ("chrome", "msedge", "edge", "microsoft edge", "brave", "firefox", "opera", "vivaldi")
                or p_name in self.PROTECTED_BROWSER_PROCESSES
            ):
                is_confirmed = bool(args.get("confirmed", False))
                if not is_confirmed:
                    return (
                        PolicyDecision.CONFIRMATION_REQUIRED,
                        f"Terminating '{p_name}' via kill_process requires your confirmation. Say yes to confirm, or ask to close the browser."
                    )

        # 3. Enforce User Confirmation for Destructive Actions
        if clean_name in self.DANGEROUS_ACTIONS:
            op_label = self.DANGEROUS_ACTIONS[clean_name]
            is_confirmed = bool(args.get("confirmed", False))
            if not is_confirmed:
                return (
                    PolicyDecision.CONFIRMATION_REQUIRED,
                    f"Are you sure you want me to proceed with {op_label}? Say yes to confirm or no to cancel."
                )

        # 4. Git write operations gating via git_quick_action
        if clean_name == "git_quick_action":
            act = str(args.get("action") or "").strip().lower().replace(" ", "_").replace("-", "_")
            if act in ("commit_all", "commit", "push", "sync", "reset", "checkout"):
                if not bool(args.get("confirmed", False)):
                    return (
                        PolicyDecision.CONFIRMATION_REQUIRED,
                        f"Git action '{act}' modifies repository history or remote state and requires explicit user confirmation."
                    )

        # 5. Overwrite Protection for Existing Files
        if clean_name == "write_file":
            raw_path = str(args.get("path") or args.get("file_path") or "").strip()
            if raw_path:
                norm_path = os.path.abspath(os.path.expanduser(os.path.expandvars(raw_path)))
                if os.path.exists(norm_path):
                    if not bool(args.get("confirmed", False)):
                        return (
                            PolicyDecision.CONFIRMATION_REQUIRED,
                            f"Action blocked: Overwriting existing file '{raw_path}' requires explicit user confirmation."
                        )

        # 6. Central gating for terminal command execution (defense-in-depth).
        # Even though run_terminal_command performs its own keyword check, we re-evaluate here
        # so destructive shell commands are caught at the policy boundary regardless of caller.
        if clean_name == "run_terminal_command":
            command = str(args.get("command") or "")
            if command and self._is_destructive_command(command):
                if not bool(args.get("confirmed", False)):
                    return (
                        PolicyDecision.CONFIRMATION_REQUIRED,
                        f"Terminal command appears destructive or high-risk and requires explicit confirmation: '{command[:120]}'"
                    )

        # 7. Probationary Promotion Flow for Dynamically Synthesized Tools (Item 4.4)
        try:
            from backend.sandbox.self_healing import self_healing_synthesizer
            if self_healing_synthesizer.is_tool_probationary(clean_name):
                is_confirmed = bool(args.get("confirmed", False))
                if not is_confirmed:
                    return (
                        PolicyDecision.CONFIRMATION_REQUIRED,
                        f"Action blocked: Dynamically synthesized tool '{clean_name}' is in probationary status and requires user approval before live execution."
                    )
        except Exception as e:
            logger.debug(f"[PolicyEngine] Error evaluating probationary status for '{clean_name}': {e}")

        return PolicyDecision.ALLOW, "Approved by safety policy engine"

    def _is_destructive_command(self, command: str) -> bool:
        """Detect destructive/high-risk shell commands (deletion, RCE chains, disk/registry/service tampering)."""
        try:
            from backend.tools.coding import DESTRUCTIVE_COMMAND_KEYWORDS, DESTRUCTIVE_COMMAND_PATTERNS
            low = command.lower()
            if any(kw in low for kw in DESTRUCTIVE_COMMAND_KEYWORDS):
                return True
            if any(pat.search(command) for pat in DESTRUCTIVE_COMMAND_PATTERNS):
                return True
        except Exception:
            # Fail-closed: if detection cannot run, treat as destructive to be safe.
            return True
        return False


# Global safety policy instance
safety_policy = SafetyPolicyEngine()
