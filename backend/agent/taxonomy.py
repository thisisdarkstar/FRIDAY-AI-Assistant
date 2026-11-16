"""
FRIDAY Failure Taxonomy & Evidence-Driven Recovery Subsystem
Authoritative 20-category classification of agent failures with
evidence-driven retry and strategy progression policies.
"""

import time
import logging
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


class FailureType(str, Enum):
    """
    Authoritative 20-category failure taxonomy for autonomous agent execution.
    Replaces generic 'tool failed' errors with precise diagnostic classifications.
    """
    CAPABILITY_MISSING = "CAPABILITY_MISSING"              # Required tool or skill is not installed or available
    TOOL_NOT_FOUND = "TOOL_NOT_FOUND"                      # LLM referenced a non-existent tool name
    INVALID_INPUT = "INVALID_INPUT"                        # Tool arguments violated schema, missing required params
    PRECONDITION_FAILED = "PRECONDITION_FAILED"            # Required state (e.g. app open, file exists) was false
    AUTH_REQUIRED = "AUTH_REQUIRED"                        # 401, 403, login wall, credentials missing
    NETWORK_FAILURE = "NETWORK_FAILURE"                    # Connection refused, timeout, DNS resolution failure
    TIMEOUT = "TIMEOUT"                                    # Step or tool exceeded time limit
    UI_CHANGED = "UI_CHANGED"                              # Layout shifted, modal blocking, unexpected overlay
    ELEMENT_NOT_FOUND = "ELEMENT_NOT_FOUND"                # Target selector, accessible role/name, or text missing
    APPLICATION_NOT_RUNNING = "APPLICATION_NOT_RUNNING"    # Target process or window is not active or present
    APPLICATION_CRASHED = "APPLICATION_CRASHED"            # Process exited with error code or terminated unexpectedly
    PERMISSION_DENIED = "PERMISSION_DENIED"                # OS file permission, administrator/sudo required
    DEPENDENCY_MISSING = "DEPENDENCY_MISSING"              # Python package or system binary not installed
    TOOL_BUG = "TOOL_BUG"                                  # Internal exception inside tool code
    WRONG_RESULT = "WRONG_RESULT"                          # Tool executed but returned an unexpected or empty payload
    VERIFICATION_FAILED = "VERIFICATION_FAILED"            # Post-execution predicate or observation check failed
    USER_CANCELLED = "USER_CANCELLED"                      # User interrupted via voice barge-in, button, or signal
    RESOURCE_LIMIT = "RESOURCE_LIMIT"                      # Rate limit, disk full, out of memory, GPU quota
    SAFETY_BLOCKED = "SAFETY_BLOCKED"                      # Harmful command, destructive operation blocked
    UNKNOWN = "UNKNOWN"                                    # Unclassified failure


class FailureDiagnosis(BaseModel):
    """Structured diagnostic analysis of an execution failure."""
    failure_type: FailureType = FailureType.UNKNOWN
    step_id: Optional[str] = None
    action_name: Optional[str] = None
    error_message: str = ""
    evidence: Dict[str, Any] = Field(default_factory=dict)
    attempt_number: int = 1
    max_attempts: int = 5
    recommended_strategy: str = ""
    can_retry: bool = True
    needs_reobservation: bool = True
    needs_capability_acquisition: bool = False
    needs_human_escalation: bool = False
    timestamp: float = Field(default_factory=time.time)


class RecoveryPolicy:
    """
    Evidence-driven retry and strategy progression rules.
    Philosophy: Never retry the exact same failing action without re-observing.
    Strategy Progression:
      - Attempt 1: Original strategy
      - Attempt 2: Correct obvious error (same tool, adjusted parameters or re-observed locator)
      - Attempt 3: Alternative strategy (alternative tool, e.g. UIA vs DOM vs coordinate click)
      - Attempt 4: Capability acquisition / deeper research
      - Attempt 5: Fail gracefully or escalate to human
    """

    NON_RETRYABLE_TYPES = {
        FailureType.USER_CANCELLED,
        FailureType.SAFETY_BLOCKED,
        FailureType.PERMISSION_DENIED,
    }

    @classmethod
    def determine_strategy(
        cls,
        failure_type: FailureType,
        attempt: int,
        error_msg: str = "",
        action_name: str = ""
    ) -> Dict[str, Any]:
        """
        Determines the next recovery action based on failure type and attempt count.
        """
        # Immediate exit conditions
        if failure_type in cls.NON_RETRYABLE_TYPES:
            return {
                "can_retry": False,
                "strategy": "ABORT_NON_RETRYABLE",
                "description": f"Failure type {failure_type.value} cannot be retried automatically.",
                "needs_reobservation": False,
                "needs_capability_acquisition": False,
                "needs_human_escalation": failure_type == FailureType.PERMISSION_DENIED,
            }

        if attempt >= 5:
            return {
                "can_retry": False,
                "strategy": "FAIL_GRACEFUL",
                "description": f"Exceeded maximum recovery attempts (attempt {attempt}/5).",
                "needs_reobservation": False,
                "needs_capability_acquisition": False,
                "needs_human_escalation": True,
            }

        if failure_type == FailureType.CAPABILITY_MISSING or failure_type == FailureType.DEPENDENCY_MISSING:
            return {
                "can_retry": True,
                "strategy": "ACQUIRE_CAPABILITY",
                "description": f"Attempt {attempt}: Acquire missing capability or dependency.",
                "needs_reobservation": False,
                "needs_capability_acquisition": True,
                "needs_human_escalation": False,
            }

        if attempt == 1:
            return {
                "can_retry": True,
                "strategy": "CORRECT_OBVIOUS_ERROR",
                "description": "Attempt 2: Re-observe state and adjust locator or parameters.",
                "needs_reobservation": True,
                "needs_capability_acquisition": False,
                "needs_human_escalation": False,
            }
        elif attempt == 2:
            return {
                "can_retry": True,
                "strategy": "ALTERNATIVE_STRATEGY",
                "description": "Attempt 3: Switch to alternative tool or locator modality.",
                "needs_reobservation": True,
                "needs_capability_acquisition": False,
                "needs_human_escalation": False,
            }
        elif attempt == 3:
            return {
                "can_retry": True,
                "strategy": "RESEARCH_AND_ACQUIRE",
                "description": "Attempt 4: Deep research or dynamic capability acquisition.",
                "needs_reobservation": True,
                "needs_capability_acquisition": True,
                "needs_human_escalation": False,
            }
        else:
            return {
                "can_retry": False,
                "strategy": "FAIL_GRACEFUL",
                "description": "Attempt 5: Graceful failure with diagnostic summary.",
                "needs_reobservation": False,
                "needs_capability_acquisition": False,
                "needs_human_escalation": True,
            }


def classify_failure(
    error_input: Any,
    action_name: Optional[str] = None,
    step_id: Optional[str] = None,
    attempt_number: int = 1,
    world_evidence: Optional[Dict[str, Any]] = None,
) -> FailureDiagnosis:
    """
    Analyzes error messages, exception details, and world evidence to produce
    a structured FailureDiagnosis with an authoritative FailureType.
    """
    err_str = str(error_input or "").strip()
    err_lower = err_str.lower()
    evidence = world_evidence or {}

    failure_type = FailureType.UNKNOWN

    # 1. User Cancellation
    if "cancel" in err_lower or "barge-in" in err_lower or "interrupted" in err_lower:
        failure_type = FailureType.USER_CANCELLED

    # 2. Safety / Blocked
    elif "safety" in err_lower or "blocked" in err_lower or "forbidden command" in err_lower:
        failure_type = FailureType.SAFETY_BLOCKED

    # 3. Permissions / Access Denied
    elif "permission denied" in err_lower or "access is denied" in err_lower or "unauthorized access" in err_lower:
        failure_type = FailureType.PERMISSION_DENIED

    # 4. Authentication / Login Wall
    elif "401" in err_lower or "403" in err_lower or "login" in err_lower or "authentication required" in err_lower or "api key" in err_lower:
        failure_type = FailureType.AUTH_REQUIRED

    # 5. Network / Connection
    elif "connection refused" in err_lower or "name or service not known" in err_lower or "network" in err_lower or "getaddrinfo" in err_lower:
        failure_type = FailureType.NETWORK_FAILURE

    # 6. Timeouts
    elif "timeout" in err_lower or "timed out" in err_lower:
        failure_type = FailureType.TIMEOUT

    # 7. Capability Missing / Tool Missing
    elif "no tool registered" in err_lower or "tool not found" in err_lower or "unknown tool" in err_lower:
        failure_type = FailureType.TOOL_NOT_FOUND
    elif "capability missing" in err_lower or "skill not found" in err_lower:
        failure_type = FailureType.CAPABILITY_MISSING

    # 8. Dependency Missing
    elif "no module named" in err_lower or "command not found" in err_lower or "is not recognized as an internal or external command" in err_lower:
        failure_type = FailureType.DEPENDENCY_MISSING

    # 9. Invalid Arguments
    elif "missing required argument" in err_lower or "unexpected keyword argument" in err_lower or "invalid parameter" in err_lower or "validation error" in err_lower:
        failure_type = FailureType.INVALID_INPUT

    # 10. Application Not Running / Crashed
    elif ("application" in err_lower and "not found" in err_lower) or "app not found" in err_lower or "process not running" in err_lower or "window not found" in err_lower or "target application closed" in err_lower:
        failure_type = FailureType.APPLICATION_NOT_RUNNING
    elif "crash" in err_lower or "segmentation fault" in err_lower or "core dumped" in err_lower or "exit code -9" in err_lower:
        failure_type = FailureType.APPLICATION_CRASHED

    # 11. UI Elements & Locators
    elif "element not found" in err_lower or "locator" in err_lower or "could not find element" in err_lower or "no matching element" in err_lower or "target text not found" in err_lower:
        failure_type = FailureType.ELEMENT_NOT_FOUND
    elif "modal" in err_lower or "obscured" in err_lower or "overlay" in err_lower or "ui changed" in err_lower:
        failure_type = FailureType.UI_CHANGED

    # 12. Precondition / Verification Failures
    elif "precondition" in err_lower:
        failure_type = FailureType.PRECONDITION_FAILED
    elif "verification failed" in err_lower or "predicate check failed" in err_lower or "postcondition failed" in err_lower:
        failure_type = FailureType.VERIFICATION_FAILED

    # 13. Resource Limits
    elif "rate limit" in err_lower or "out of memory" in err_lower or "disk full" in err_lower or "quota exceeded" in err_lower:
        failure_type = FailureType.RESOURCE_LIMIT

    # 14. Tool Bug
    elif "traceback" in err_lower or "exception" in err_lower:
        failure_type = FailureType.TOOL_BUG

    # Determine recovery strategy
    strategy_info = RecoveryPolicy.determine_strategy(
        failure_type=failure_type,
        attempt=attempt_number,
        error_msg=err_str,
        action_name=action_name or ""
    )

    return FailureDiagnosis(
        failure_type=failure_type,
        step_id=step_id,
        action_name=action_name,
        error_message=err_str,
        evidence=evidence,
        attempt_number=attempt_number,
        recommended_strategy=strategy_info.get("strategy", "UNKNOWN"),
        can_retry=strategy_info.get("can_retry", False),
        needs_reobservation=strategy_info.get("needs_reobservation", True),
        needs_capability_acquisition=strategy_info.get("needs_capability_acquisition", False),
        needs_human_escalation=strategy_info.get("needs_human_escalation", False),
    )
