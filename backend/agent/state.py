"""
FRIDAY Autonomous Agent State & World Model Contracts
Provides strongly-typed schemas for task decomposition, execution tracking,
measurable success predicates, and real-time desktop/browser world observations.
"""

from enum import Enum
import time
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class TaskStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    VERIFYING = "verifying"
    COMPLETED = "completed"
    FAILED = "failed"
    RECOVERING = "recovering"


class TaskState(str, Enum):
    """
    Authoritative 12-state lifecycle for autonomous tasks in FRIDAY.
    Replaces fragmented, scattered boolean flags with a single source of truth.
    """
    CREATED = "created"
    UNDERSTANDING = "understanding"
    PLANNING = "planning"
    RESOLVING_CAPABILITIES = "resolving_capabilities"
    EXECUTING = "executing"
    WAITING_FOR_OBSERVATION = "waiting_for_observation"
    VERIFYING = "verifying"
    RECOVERING = "recovering"
    ACQUIRING_CAPABILITY = "acquiring_capability"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class SuccessPredicate(BaseModel):
    """
    Measurable terminal condition for an action step or overall user goal.
    Evaluated against real-world state to prevent false completions.
    """
    predicate_type: str = Field(
        description="Type: 'url_contains', 'window_active', 'ui_element_visible', 'media_playing', 'file_exists', 'text_contains', 'custom_js'"
    )
    target: str = Field(default="", description="Identifier, URL substring, file path, or control/text name")
    expected_value: Any = True
    timeout_seconds: float = 10.0


class TaskStep(BaseModel):
    """A discrete unit of work within a task plan."""
    id: str
    description: str
    action_name: str
    arguments: Dict[str, Any] = Field(default_factory=dict)
    success_predicates: List[SuccessPredicate] = Field(default_factory=list)
    status: TaskStatus = TaskStatus.PENDING
    retries_taken: int = 0
    max_retries: int = 3
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class TaskPlan(BaseModel):
    """Structured multi-step execution plan for an autonomous goal."""
    goal: str
    created_at: float = Field(default_factory=time.time)
    terminal_predicates: List[SuccessPredicate] = Field(default_factory=list)
    steps: List[TaskStep] = Field(default_factory=list)
    current_step_index: int = 0
    is_complete: bool = False
    context_variables: Dict[str, Any] = Field(default_factory=dict)

    def current_step(self) -> Optional[TaskStep]:
        if 0 <= self.current_step_index < len(self.steps):
            return self.steps[self.current_step_index]
        return None

    def advance(self) -> None:
        self.current_step_index += 1
        if self.current_step_index >= len(self.steps):
            if not self.terminal_predicates and not any(s.status == TaskStatus.FAILED for s in self.steps):
                self.is_complete = True


class TaskContext(BaseModel):
    """
    Authoritative state container for an active or past autonomous task.
    Enforces a single source of truth across planning, execution, and UI telemetry.
    """
    task_id: str
    goal: str
    state: TaskState = TaskState.CREATED
    plan: Optional[TaskPlan] = None
    created_at: float = Field(default_factory=time.time)
    started_at: Optional[float] = None
    completed_at: Optional[float] = None
    timeout_seconds: float = 120.0
    step_timeout_seconds: float = 30.0
    cancel_requested: bool = False
    cancellation_reason: Optional[str] = None
    last_error: Optional[str] = None
    last_failure_type: Optional[str] = None
    recovery_history: List[Dict[str, Any]] = Field(default_factory=list)
    state_transitions: List[Dict[str, Any]] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    history: List[Dict[str, Any]] = Field(default_factory=list)

    def transition_to(self, new_state: TaskState, metadata: Optional[Dict[str, Any]] = None) -> None:
        """Transition task to new state with audit history."""
        old_state = self.state
        self.state = new_state
        entry = {
            "from": old_state.value if hasattr(old_state, "value") else str(old_state),
            "to": new_state.value if hasattr(new_state, "value") else str(new_state),
            "timestamp": time.time(),
            "metadata": metadata or {}
        }
        self.state_transitions.append(entry)


class WindowInfo(BaseModel):
    """Metadata for an active or visible application window."""
    handle: int = 0
    title: str = ""
    process_name: str = ""
    is_active: bool = False
    bounds: List[int] = Field(default_factory=list)  # [left, top, right, bottom]


class BrowserState(BaseModel):
    """State of connected or active browser session."""
    is_available: bool = False
    active_tab_url: str = ""
    active_tab_title: str = ""
    dom_interactive_count: int = 0
    is_media_playing: Optional[bool] = None


class UIControlInfo(BaseModel):
    """Interactive control extracted from accessibility tree (UIA) or DOM."""
    name: str = ""
    control_type: str = ""
    automation_id: str = ""
    bounding_box: Optional[List[int]] = None
    is_enabled: bool = True


class WorldState(BaseModel):
    """
    Synthesized snapshot of the computer environment.
    Combines Win32 active window, UIA controls, Browser DOM, and screen OCR.
    """
    timestamp: float = Field(default_factory=time.time)
    active_window: Optional[WindowInfo] = None
    all_windows: List[WindowInfo] = Field(default_factory=list)
    browser: BrowserState = Field(default_factory=BrowserState)
    controls: List[UIControlInfo] = Field(default_factory=list)
    visible_text_summary: str = ""
    focused_control_name: str = ""
