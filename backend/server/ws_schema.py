"""
FRIDAY AI - WebSocket Protocol Specification & Event Schemas (Version 1)
Enforces a typed, versioned event contract across backend broadcasters and desktop UI consumers.
"""

from enum import Enum
import time
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

CURRENT_WS_PROTOCOL_VERSION = 1


class WSEventType(str, Enum):
    # Core lifecycle
    STATUS = "status"
    USER_QUERY = "user_query"
    AGENT_RESPONSE = "agent_response"
    AGENT_PROCESSING = "agent_processing"
    
    # Tool and execution telemetry
    TOOL_CALL = "tool_call"
    TOOL_RESULT = "tool_result"
    TASK_PROGRESS = "task_progress"
    TASK_STATE_CHANGED = "task_state_changed"
    TASK_FAILED = "task_failed"

    # Voice & Audio
    TTS_START = "tts_start"
    TTS_STARTED = "tts_started"
    TTS_CHUNK_STARTED = "tts_chunk_started"
    TTS_END = "tts_end"
    TTS_FINISHED = "tts_finished"
    TTS_CANCELLED = "tts_cancelled"
    TTS_ERROR = "tts_error"
    VOICE_BARGE_IN = "voice.barge_in"
    WAKE_DETECTED = "wake_detected"
    VOICE_SWITCHED = "voice_switched"
    MODEL_SWITCHED = "model_switched"

    # Timers
    TIMER_CREATED = "timer_created"
    TIMER_CANCELLED = "timer_cancelled"
    TIMER_EXPIRED = "timer_expired"
    REMINDER_ALERT = "reminder_alert"

    # Gateway Heartbeat
    PING = "ping"
    PONG = "pong"
    ERROR = "error"


class WSEventEnvelope(BaseModel):
    """Authoritative Version 1 WebSocket Message Envelope."""
    v: int = Field(default=CURRENT_WS_PROTOCOL_VERSION, description="Protocol version (currently 1)")
    type: str = Field(description="Event identifier from WSEventType or custom extension")
    data: Dict[str, Any] = Field(default_factory=dict, description="Event payload dictionary")
    timestamp: float = Field(default_factory=time.time, description="Unix timestamp of message creation")


class ToolCallPayload(BaseModel):
    tool: str
    name: str
    arguments: Dict[str, Any] = Field(default_factory=dict)
    task_id: Optional[str] = None
    step_id: Optional[str] = None


class ToolResultPayload(BaseModel):
    tool: str
    name: str
    success: bool
    result: Any = None
    task_id: Optional[str] = None
    step_id: Optional[str] = None


class TaskProgressPayload(BaseModel):
    task_id: str
    goal: str
    step_index: int
    total_steps: int
    step_id: str
    description: str
    action_name: str
    status: str


class TaskFailedPayload(BaseModel):
    error: str
    failure_type: str
    recovery_history: List[Dict[str, Any]] = Field(default_factory=list)
    tools_called: List[str] = Field(default_factory=list)
    task_id: Optional[str] = None
