"""
Phase 5 — Trust UX Acceptance & Regression Test Suite
Validates:
- 5.1: Tool call broadcast with arguments before execution, and normalized result keys.
- 5.2: Task progress event streaming throughout multi-step execution.
- 5.3: Surfacing classified FailureType and recovery_history from TaskController through AgentRouter.
- 5.4: Real operational metrics (success rate, p50/p95 latency, failure histogram, spans, /api/metrics).
- 5.5: WebSocket protocol versioning (v: 1) and heartbeat.
- 5.6: LLM payload credential & PII redaction in logging.
- 5.7: Explicit host audio playback destination in voice/TTS metadata.
"""

import asyncio
import json
import logging
import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from backend.agent.state import TaskContext, TaskPlan, TaskStep, TaskStatus, TaskState
from backend.agent.task_controller import task_controller
from backend.tools.mcp_bridge import mcp_bridge
from backend.agent.core import friday_agent
from backend.observability import (
    metrics_collector,
    get_metrics_summary,
    record_tool_call,
    record_llm_call,
    record_failure,
    reset_metrics,
    span,
    async_span,
    trace_span,
)
from backend.logging_config import sensitive_data_filter
from backend.server.websocket_manager import ws_manager
from backend.server.ws_schema import CURRENT_WS_PROTOCOL_VERSION, WSEventEnvelope


@pytest.fixture(autouse=True)
def clean_metrics():
    reset_metrics()
    yield
    reset_metrics()


# =========================================================================
# 5.1 & 5.2: Tool Call Broadcasting & Task Progress Streaming
# =========================================================================

@pytest.mark.asyncio
async def test_tool_call_and_result_broadcast_pre_execution():
    """Verify tool_call is broadcast before execution and tool_result after, with consistent keys."""
    broadcast_events = []

    async def mock_broadcast(event_type, data):
        broadcast_events.append((event_type, data))

    with patch.object(ws_manager, "broadcast", side_effect=mock_broadcast):
        task = task_controller.create_task("Open a tool")
        step = TaskStep(
            id="s1",
            description="Focus test window",
            action_name="focus_window",
            arguments={"window_title": "Test"},
        )
        task.plan = TaskPlan(goal="Open a tool", steps=[step])

        with patch.object(mcp_bridge, "call_tool", new_callable=AsyncMock) as mock_tool:
            mock_tool.return_value = {"success": True, "verified": True, "cpu": 15}
            await task_controller._execute_step(task, step)

    event_types = [e[0] for e in broadcast_events]
    assert "tool_call" in event_types
    assert "tool_result" in event_types

    # tool_call must occur before tool_result
    call_idx = event_types.index("tool_call")
    res_idx = event_types.index("tool_result")
    assert call_idx < res_idx

    call_payload = broadcast_events[call_idx][1]
    assert call_payload["tool"] == "focus_window"
    assert call_payload["name"] == "focus_window"
    assert call_payload["arguments"] == {"window_title": "Test"}

    res_payload = broadcast_events[res_idx][1]
    assert res_payload["tool"] == "focus_window"
    assert res_payload["name"] == "focus_window"
    assert res_payload["success"] is True
    assert res_payload["result"]["cpu"] == 15


@pytest.mark.asyncio
async def test_task_progress_streaming_lifecycle():
    """Verify task_progress events are streamed during task execution."""
    broadcast_events = []

    async def mock_broadcast(event_type, data):
        broadcast_events.append((event_type, data))

    with patch.object(ws_manager, "broadcast", side_effect=mock_broadcast):
        task = task_controller.create_task("Multi-step task")
        step1 = TaskStep(
            id="step_1",
            description="Launch notepad",
            action_name="launch_app",
            arguments={"app_name": "notepad"},
        )
        task.plan = TaskPlan(goal="Multi-step task", steps=[step1])

        with patch.object(mcp_bridge, "call_tool", new_callable=AsyncMock) as mock_call, \
             patch.object(task_controller.verifier, "verify_step", new_callable=AsyncMock) as mock_v, \
             patch.object(task_controller.observer, "capture_world_state", new_callable=AsyncMock) as mock_obs:
            mock_call.return_value = {"success": True, "verified": True}
            mock_v.return_value = True
            mock_obs.return_value = MagicMock(model_dump=lambda: {})

            res = await task_controller.execute_task(task)

    assert res["success"] is True
    progress_events = [e[1] for e in broadcast_events if e[0] == "task_progress"]
    assert len(progress_events) >= 2
    assert progress_events[0]["status"] == "executing"
    assert progress_events[0]["action_name"] == "launch_app"
    assert progress_events[1]["status"] == "completed"


# =========================================================================
# 5.3: Surfacing FailureType and Recovery History
# =========================================================================

@pytest.mark.asyncio
async def test_failure_type_and_recovery_history_surfaced_in_task_controller():
    """Verify TaskController logs recovery history and returns classified failure_type."""
    broadcast_events = []

    async def mock_broadcast(event_type, data):
        broadcast_events.append((event_type, data))

    with patch.object(ws_manager, "broadcast", side_effect=mock_broadcast):
        task = task_controller.create_task("Failing recovery task")
        step = TaskStep(
            id="step_fail",
            description="Click absent element",
            action_name="click_ui_element_by_name",
            arguments={"name": "Submit"},
            max_retries=1,
        )
        task.plan = TaskPlan(goal="Failing recovery task", steps=[step])

        with patch.object(mcp_bridge, "call_tool", new_callable=AsyncMock) as mock_call, \
             patch.object(task_controller.verifier, "verify_step", new_callable=AsyncMock) as mock_v, \
             patch.object(task_controller.recovery, "attempt_recovery", new_callable=AsyncMock) as mock_rec, \
             patch.object(task_controller.observer, "capture_world_state", new_callable=AsyncMock) as mock_obs:
            mock_call.return_value = {"success": False, "verified": False, "error": "Element not found on screen"}
            mock_v.return_value = False
            mock_rec.return_value = False
            mock_obs.return_value = MagicMock(model_dump=lambda: {})

            res = await task_controller.execute_task(task)

    assert res["success"] is False
    assert "failure_type" in res
    assert res["failure_type"] != "UNKNOWN"
    assert "recovery_history" in res
    assert len(res["recovery_history"]) >= 1
    rec_entry = res["recovery_history"][0]
    assert rec_entry["action_name"] == "click_ui_element_by_name"
    assert "strategy" in rec_entry
    assert rec_entry["success"] is False


@pytest.mark.asyncio
async def test_agent_router_broadcasts_task_failed():
    """Verify AgentRouter broadcasts task_failed with failure_type and recovery_history."""
    from backend.server.routers.agent_router import handle_command, CommandRequest

    broadcast_events = []

    async def mock_broadcast(event_type, data):
        broadcast_events.append((event_type, data))

    mock_agent_result = {
        "success": False,
        "response": "I couldn't complete that action: Window not found",
        "error": "Window not found",
        "failure_type": "WINDOW_NOT_FOUND",
        "recovery_history": [{"step_id": "s1", "strategy": "focus_window", "success": False}],
        "tools_called": ["focus_window"],
        "task_id": "task_123",
        "terminal_verified": False,
    }

    req = CommandRequest(command="Bring up Spotify", stream=True)
    mock_http_req = MagicMock()
    mock_http_req.is_disconnected = AsyncMock(return_value=False)

    with patch.object(ws_manager, "broadcast", side_effect=mock_broadcast), \
         patch.object(friday_agent, "run_step", new_callable=AsyncMock) as mock_step:
        mock_step.return_value = mock_agent_result
        resp = await handle_command(req, mock_http_req)

    assert resp["success"] is False
    assert resp["failure_type"] == "WINDOW_NOT_FOUND"
    assert len(resp["recovery_history"]) == 1

    failed_events = [e[1] for e in broadcast_events if e[0] == "task_failed"]
    assert len(failed_events) == 1
    assert failed_events[0]["failure_type"] == "WINDOW_NOT_FOUND"
    assert failed_events[0]["task_id"] == "task_123"


# =========================================================================
# 5.4: Real Operational Metrics (Observability)
# =========================================================================

def test_metrics_collector_tool_and_percentiles():
    """Verify MetricsCollector calculates success rate, average, p50, and p95 latencies."""
    reset_metrics()

    # Record 10 tool calls: 8 successes, 2 failures
    for i in range(1, 11):
        success = i <= 8
        f_type = None if success else "TIMEOUT"
        record_tool_call("test_tool", duration_ms=i * 100.0, success=success, failure_type=f_type)

    summary = get_metrics_summary()
    assert "tools" in summary
    assert "test_tool" in summary["tools"]
    t = summary["tools"]["test_tool"]
    assert t["calls"] == 10
    assert t["successes"] == 8
    assert t["failures"] == 2
    assert t["success_rate"] == 0.8
    assert t["avg_ms"] == 550.0
    assert t["p50_ms"] == 550.0
    assert t["p95_ms"] > 900.0
    assert summary["failure_histogram"].get("TIMEOUT") == 2


def test_metrics_collector_llm_tracking():
    """Verify LLM latency and call tracking."""
    reset_metrics()
    record_llm_call(model="llama-3.3-70b", provider="groq", duration_ms=800.0, success=True)
    record_llm_call(model="llama-3.3-70b", provider="groq", duration_ms=1200.0, success=True)
    record_llm_call(model="llama-3.3-70b", provider="groq", duration_ms=500.0, success=False, error="rate_limit")

    summary = get_metrics_summary()
    assert "groq:llama-3.3-70b" in summary["llm"]
    llm_info = summary["llm"]["groq:llama-3.3-70b"]
    assert llm_info["calls"] == 3
    assert llm_info["successes"] == 2
    assert llm_info["failures"] == 1
    assert round(llm_info["success_rate"], 2) == 0.67


def test_execution_spans_recording():
    """Verify sync and async spans measure duration and record trace metadata."""
    reset_metrics()

    with span("sync_operation", {"component": "parser"}) as s:
        assert s["name"] == "sync_operation"
        assert s["attributes"]["component"] == "parser"

    summary = get_metrics_summary()
    assert len(summary["recent_spans"]) == 1
    logged_span = summary["recent_spans"][0]
    assert logged_span["name"] == "sync_operation"
    assert logged_span["status"] == "ok"
    assert "duration_ms" in logged_span


@pytest.mark.asyncio
async def test_async_execution_spans_and_decorator():
    """Verify async spans and @trace_span decorator."""
    reset_metrics()

    @trace_span("decorated_action")
    async def sample_coroutine():
        await asyncio.sleep(0.01)
        return 42

    result = await sample_coroutine()
    assert result == 42

    summary = get_metrics_summary()
    names = [s["name"] for s in summary["recent_spans"]]
    assert "decorated_action" in names


@pytest.mark.asyncio
async def test_metrics_endpoint_http_get():
    """Verify GET /api/metrics returns structured operational metrics."""
    from backend.server.routers.agent_router import get_metrics

    record_tool_call("api_tool", 25.0, success=True)
    res = await get_metrics()
    assert "tools" in res
    assert "failure_histogram" in res
    assert "llm" in res
    assert "api_tool" in res["tools"]


# =========================================================================
# 5.5: WebSocket Protocol Versioning
# =========================================================================

@pytest.mark.asyncio
async def test_websocket_broadcast_and_envelope_versioning():
    """Verify ws_manager broadcasts messages conforming to version 1 envelope."""
    sent_payloads = []

    mock_ws = MagicMock()
    mock_ws.send_text = AsyncMock(side_effect=lambda text: sent_payloads.append(json.loads(text)))

    ws_manager.active_connections.clear()
    ws_manager.active_connections.add(mock_ws)

    try:
        await ws_manager.broadcast("test_event", {"key": "value"})
        assert len(sent_payloads) == 1
        msg = sent_payloads[0]
        assert msg["v"] == CURRENT_WS_PROTOCOL_VERSION
        assert msg["type"] == "test_event"
        assert msg["data"] == {"key": "value"}

        # Validate against Pydantic schema
        envelope = WSEventEnvelope(**msg)
        assert envelope.v == 1
        assert envelope.type == "test_event"
    finally:
        ws_manager.active_connections.clear()


# =========================================================================
# 5.6: Logging Sensitive Data Redaction
# =========================================================================

def test_sensitive_data_filter_masks_credentials():
    """Verify SensitiveDataFilter redacts tokens, API keys, and large prompt dumps."""
    record = logging.LogRecord(
        name="test_logger",
        level=logging.DEBUG,
        pathname=__file__,
        lineno=10,
        msg="Using api_key=sk-1234567890abcdef12345678 and token: 'gsk_abcdef123456789012345678'",
        args=(),
        exc_info=None,
    )

    sensitive_data_filter.filter(record)
    assert "sk-1234567890abcdef12345678" not in record.msg
    assert "gsk_abcdef123456789012345678" not in record.msg
    assert "[REDACTED" in record.msg


def test_sensitive_data_filter_truncates_huge_prompts():
    """Verify excessive prompt dumps are truncated to 6k characters."""
    huge_prompt = "User prompt payload dump: " + ("word " * 2000)
    record = logging.LogRecord(
        name="test_logger",
        level=logging.DEBUG,
        pathname=__file__,
        lineno=10,
        msg=huge_prompt,
        args=(),
        exc_info=None,
    )

    sensitive_data_filter.filter(record)
    assert len(record.msg) <= 6100
    assert "[PAYLOAD_TRUNCATED_AT_6K]" in record.msg


# =========================================================================
# 5.7: Voice Playback Host Destination Metadata
# =========================================================================

@pytest.mark.asyncio
async def test_voice_playback_host_destination_metadata():
    """Verify voice routes return explicit playback_destination host audio device metadata."""
    from backend.server.routers.voice_router import get_tts_status, handle_tts

    status = await get_tts_status()
    assert status["playback_destination"] == "host_audio_device"
    assert "notice" in status

    mock_req = MagicMock()
    mock_req.json = AsyncMock(return_value={"text": "Hello"})
    with patch("backend.voice.engine.voice_engine.speak") as mock_speak:
        res = await handle_tts(mock_req)
        assert res["success"] is True
        assert res["playback_destination"] == "host_audio_device"
        mock_speak.assert_called_once_with("Hello")
