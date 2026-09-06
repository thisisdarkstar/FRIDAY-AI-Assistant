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

    def __init__(self, workspace_root: Optional[str] = None):
        self.workspace_root = os.path.abspath(workspace_root or os.getcwd()).lower()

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

        # 1. Check Protected Directory Boundaries for Deletion Tools
        if clean_name in ("delete_file", "delete_directory"):
            raw_path = str(args.get("file_path") or args.get("directory_path") or args.get("path") or "").strip()
            if raw_path:
                norm_path = os.path.abspath(os.path.expanduser(os.path.expandvars(raw_path))).lower()

                # Deny deletion of root directories or system folders
                if self.is_protected_directory(norm_path):
                    return PolicyDecision.DENY, f"Action blocked: Cannot delete path within protected system directory or drive root: '{raw_path}'"

                # Deny self-deletion of project workspace root
                if norm_path == self.workspace_root or norm_path == os.path.dirname(self.workspace_root):
                    return PolicyDecision.DENY, "Action blocked: Cannot delete active project repository root directory."

        # 2. Check Protected Process Termination Boundaries
        if clean_name in ("kill_process", "close_app"):
            p_name = str(args.get("process_name") or args.get("name") or args.get("app_name") or "").strip().lower()
            if not p_name.endswith(".exe") and (p_name + ".exe") in self.PROTECTED_PROCESSES:
                p_name = p_name + ".exe"

            if p_name in self.PROTECTED_PROCESSES:
                return PolicyDecision.DENY, f"Action blocked: Cannot terminate critical Windows system process '{p_name}'"

            # Protect browser executables from unconfirmed wholesale termination
            clean_base = p_name.replace(".exe", "")
            if clean_base in ("chrome", "msedge", "brave", "firefox", "opera", "vivaldi") or p_name in self.PROTECTED_BROWSER_PROCESSES:
                is_confirmed = bool(args.get("confirmed", False))
                if not is_confirmed:
                    return (
                        PolicyDecision.CONFIRMATION_REQUIRED,
                        f"Action blocked: Wholesale termination of browser process '{p_name}' requires explicit user confirmation. To close a specific website or tab, use 'close_browser_tab'."
                    )

        # 3. Enforce User Confirmation for Destructive Actions
        if clean_name in self.DANGEROUS_ACTIONS:
            op_label = self.DANGEROUS_ACTIONS[clean_name]
            is_confirmed = bool(args.get("confirmed", False))
            if not is_confirmed:
                return (
                    PolicyDecision.CONFIRMATION_REQUIRED,
                    f"Action '{clean_name}' ({op_label}) requires explicit user confirmation before execution."
                )

        return PolicyDecision.ALLOW, "Approved by safety policy engine"


# Global safety policy instance
safety_policy = SafetyPolicyEngine()
