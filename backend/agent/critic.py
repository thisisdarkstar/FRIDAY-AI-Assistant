"""
FRIDAY Pre-Execution Tool Critic & Domain-Scoped Exposure Subsystem
Validates tool invocations for schema compliance, environment readiness,
and safety before execution, while scoping available tools by active domain.
"""

import re
import logging
from typing import Any, Dict, List, Optional, Set, Tuple
from pydantic import BaseModel, Field

from backend.agent.contracts import (
    ActionEnvironment,
    RiskLevel,
    SemanticToolContract,
    tool_contract_registry
)
from backend.agent.taxonomy import FailureType

logger = logging.getLogger(__name__)


class CriticVerdict(BaseModel):
    """The authoritative evaluation verdict issued by ToolCritic before tool execution."""
    approved: bool = True
    reason: Optional[str] = None
    failure_type: Optional[FailureType] = None
    risk_level: RiskLevel = RiskLevel.LOW
    sanitized_arguments: Dict[str, Any] = Field(default_factory=dict)


class ToolCritic:
    """
    Deterministic guardian evaluating tool calls:
    1. Dangerous commands / destructive actions blocked (Safety Filter)
    2. Tool contract registration & existence
    3. Parameter presence and schema constraints
    4. Environmental preconditions (process running, window visible, file exists)
    """

    # Dangerous command regex patterns for shell/system commands
    DANGEROUS_PATTERNS = [
        r"\brm\s+-[rf]{1,2}\s+[/~]",              # rm -rf / or ~
        r"\bdel\s+/[sfaq]{1,4}\s+[a-zA-Z]:\\",     # del /s /q C:\
        r"\bformat\s+[a-zA-Z]:",                   # format C:
        r"\bdiskpart\b",                           # diskpart
        r"\bdrop\s+database\b",                    # drop database
        r"\bshutdown\s+/[srft]",                   # shutdown /s
        r"\breboot\b",                             # reboot
        r":\(\)\s*\{\s*:\s*\|\s*:\s*&\s*\}\s*;",  # fork bomb
    ]

    def validate_tool_call(
        self,
        tool_name: str,
        arguments: Dict[str, Any],
        world_state: Any = None,
        bridge: Any = None,
    ) -> CriticVerdict:
        """
        Evaluate a candidate tool invocation before it reaches the execution bridge.
        Returns a CriticVerdict indicating approval or safety/schema denial.
        """
        # 1. Safety Filter Check
        safety_violation = self._check_safety(tool_name, arguments)
        if safety_violation:
            logger.warning(f"[ToolCritic] SAFETY BLOCKED tool '{tool_name}': {safety_violation}")
            return CriticVerdict(
                approved=False,
                reason=safety_violation,
                failure_type=FailureType.SAFETY_BLOCKED,
                risk_level=RiskLevel.CRITICAL,
                sanitized_arguments=arguments
            )

        # 2. Registry Existence & Schema Check
        contract = tool_contract_registry.get(tool_name, bridge=bridge)
        if not contract:
            logger.warning(f"[ToolCritic] TOOL NOT FOUND: '{tool_name}' not in registry.")
            return CriticVerdict(
                approved=False,
                reason=f"Tool '{tool_name}' is not registered in the authoritative tool catalog.",
                failure_type=FailureType.TOOL_NOT_FOUND,
                risk_level=RiskLevel.LOW,
                sanitized_arguments=arguments
            )

        # 3. Argument Validation & Sanitization
        sanitized_args = self._sanitize_arguments(arguments, required_params=getattr(contract, "required_parameters", None))
        param_ok, param_err = contract.validate_parameters(sanitized_args)
        if not param_ok:
            logger.warning(f"[ToolCritic] INVALID INPUT for '{tool_name}': {param_err}")
            return CriticVerdict(
                approved=False,
                reason=param_err,
                failure_type=FailureType.INVALID_INPUT,
                risk_level=contract.risk_level,
                sanitized_arguments=sanitized_args
            )

        # 4. Environmental Precondition Check
        precond_ok, precond_err = contract.validate_preconditions(sanitized_args, world_state)
        if not precond_ok:
            logger.warning(f"[ToolCritic] PRECONDITION FAILED for '{tool_name}': {precond_err}")
            return CriticVerdict(
                approved=False,
                reason=precond_err,
                failure_type=FailureType.PRECONDITION_FAILED,
                risk_level=contract.risk_level,
                sanitized_arguments=sanitized_args
            )

        # Approved
        return CriticVerdict(
            approved=True,
            reason="Approved by ToolCritic.",
            failure_type=None,
            risk_level=contract.risk_level,
            sanitized_arguments=sanitized_args
        )

    def _check_safety(self, tool_name: str, arguments: Dict[str, Any]) -> Optional[str]:
        """Inspect arguments for destructive system-level patterns."""
        if tool_name in ("shell_run", "run_shell_command", "powershell_execute"):
            cmd = str(arguments.get("command", "")).strip()
            for pattern in self.DANGEROUS_PATTERNS:
                if re.search(pattern, cmd, re.IGNORECASE):
                    return f"Potentially destructive shell command blocked: '{cmd}' matches safety rule."

        if tool_name == "delete_file":
            path = str(arguments.get("path", "")).strip().lower()
            if path in ("c:\\", "c:\\windows", "c:\\windows\\system32", "/", "/bin", "/etc"):
                return f"Attempted deletion of protected system directory: '{path}'."

        return None

    def _sanitize_arguments(self, arguments: Dict[str, Any], required_params: Optional[Any] = None) -> Dict[str, Any]:
        """Trivially sanitize arguments (strip whitespace) and remap common parameter aliases."""
        sanitized = {}
        for k, v in arguments.items():
            if isinstance(v, str):
                sanitized[k] = v.strip()
            else:
                sanitized[k] = v

        if required_params:
            try:
                from backend.tools.mcp_bridge import MCPBridge
                for req in required_params:
                    if req not in sanitized:
                        candidates = MCPBridge.ARG_ALIASES.get(req, [])
                        for cand in candidates:
                            if cand in sanitized:
                                sanitized[req] = sanitized[cand]
                                break
            except Exception:
                pass

        return sanitized


class DomainToolScoper:
    """
    Dynamically scopes available tools based on the current execution domain.
    Prevents prompt clutter (50+ tools -> ~5-8 relevant tools per step).
    """

    DOMAIN_MAPPINGS: Dict[str, Set[ActionEnvironment]] = {
        "browser": {ActionEnvironment.BROWSER},
        "web": {ActionEnvironment.BROWSER},
        "desktop": {ActionEnvironment.DESKTOP, ActionEnvironment.SYSTEM},
        "gui": {ActionEnvironment.DESKTOP, ActionEnvironment.SYSTEM},
        "coding": {ActionEnvironment.FILESYSTEM, ActionEnvironment.TERMINAL},
        "filesystem": {ActionEnvironment.FILESYSTEM},
        "terminal": {ActionEnvironment.TERMINAL},
        "system": {ActionEnvironment.SYSTEM, ActionEnvironment.DESKTOP},
    }

    @classmethod
    def get_scoped_tools(cls, domain_or_goal: str) -> List[SemanticToolContract]:
        """
        Returns relevant tool contracts for a specific domain or natural language goal.
        If no specific domain matches, returns all core safe contracts.
        """
        target_envs: Set[ActionEnvironment] = set()
        goal_lower = domain_or_goal.lower()

        for key, envs in cls.DOMAIN_MAPPINGS.items():
            if key in goal_lower:
                target_envs.update(envs)

        # If domain found, return tools matching those environments
        if target_envs:
            contracts = []
            for c in tool_contract_registry.list_contracts():
                if c.environment in target_envs:
                    contracts.append(c)
            return contracts

        # Fallback: return all registered contracts
        return tool_contract_registry.list_contracts()


# Global critic instance
tool_critic = ToolCritic()
tool_scoper = DomainToolScoper()
