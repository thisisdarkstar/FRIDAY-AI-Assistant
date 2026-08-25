"""
Unit and Integration Tests for Renewed Open-Source Architecture
Tests Silero VAD, SQLite Memory Store, MCP Bridge, and FastAPI Core.
"""

import os
import pytest
import numpy as np
from fastapi.testclient import TestClient

from backend.voice.vad import SileroVoiceDetector
from backend.memory.store import MemoryStore
from backend.tools.mcp_bridge import MCPBridge
from backend.server.app import app


def test_silero_vad_processing():
    """Test that Silero VAD initializes and processes audio chunks without error."""
    detector = SileroVoiceDetector(sample_rate=16000, threshold=0.5)
    # Generate 512 samples (32ms) of silence (zeros)
    silence_chunk = np.zeros(512, dtype=np.float32)
    onset_triggered = []
    
    def on_onset():
        onset_triggered.append(True)
        
    is_speech = detector.process_chunk(silence_chunk, on_speech_onset=on_onset)
    assert isinstance(is_speech, bool)
    assert not is_speech
    assert len(onset_triggered) == 0


def test_memory_store_lifecycle(tmp_path):
    """Test SQLite persistent memory preferences, facts, and conversation history."""
    db_file = str(tmp_path / "test_memory.db")
    store = MemoryStore(db_path=db_file)
    
    # 1. Preferences
    store.set_preference("user_name", "Chirag")
    store.set_preference("favorite_ide", "VS Code")
    assert store.get_preference("user_name") == "Chirag"
    assert store.get_preference("favorite_ide") == "VS Code"
    all_prefs = store.get_all_preferences()
    assert all_prefs["user_name"] == "Chirag"
    
    # 2. Facts and Search
    store.add_fact("User prefers dark mode for all code editors", category="ui")
    store.add_fact("Python 3.10 and Rust are primary languages", category="dev")
    
    results = store.search_memories("dark mode")
    assert len(results) >= 1
    assert "dark mode" in results[0]["content"]
    
    # 3. Conversation history
    store.log_interaction(role="user", content="Hello Friday")
    store.log_interaction(role="assistant", content="Hello Boss! Ready.")
    history = store.get_recent_history(limit=2)
    assert len(history) == 2
    assert history[0]["role"] == "user"
    assert history[1]["role"] == "assistant"


def test_mcp_bridge_manual_registration_and_execution():
    """Test MCP tool registration and OpenAI tools schema generation."""
    import asyncio
    bridge = MCPBridge()
    
    def add_numbers(a: int, b: int) -> int:
        return a + b
        
    bridge.register_manual_tool(
        name="add_numbers",
        description="Add two integers",
        input_schema={
            "type": "object",
            "properties": {
                "a": {"type": "integer"},
                "b": {"type": "integer"}
            },
            "required": ["a", "b"]
        },
        handler=add_numbers
    )
    
    tools = bridge.get_openai_tools()
    assert len(tools) == 1
    assert tools[0]["function"]["name"] == "add_numbers"
    
    result = asyncio.run(bridge.call_tool("add_numbers", {"a": 10, "b": 25}))
    assert result["success"] is True
    assert result["result"] == 35


def test_fastapi_server_endpoints(monkeypatch):
    """Test FastAPI health, system status, and command endpoints."""
    from backend.agent.core import friday_agent
    import asyncio
    
    # Mock the LLM run_step so test does not depend on a live external server
    async def mock_run_step(query, history=None):
        return {
            "success": True,
            "response": "The current time is 11:15 AM",
            "tools_called": []
        }
        
    monkeypatch.setattr(friday_agent, "run_step", mock_run_step)
    
    client = TestClient(app)
    
    # Health check
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "healthy"
    
    # System status
    res = client.get("/api/system")
    assert res.status_code == 200
    assert "cpu_percent" in res.json()
    
    # Command API
    res = client.post("/api/command", json={"command": "what is the time"})
    assert res.status_code == 200
    assert res.json()["success"] is True
    assert "11:15 AM" in res.json()["response"]


def test_desktop_and_gui_tools():
    """Test desktop and GUI modular tools."""
    from backend.tools.desktop import set_volume, change_volume
    from backend.tools.gui import get_clipboard, set_clipboard
    
    # Test clipboard helpers
    set_res = set_clipboard("FRIDAY AI Renewed")
    assert set_res["success"] is True
    get_res = get_clipboard()
    assert get_res["success"] is True
    assert get_res["content"] == "FRIDAY AI Renewed"


def test_scheduler_and_reminders():
    """Test APScheduler timer creation and listing."""
    from backend.tools.scheduler import assistant_scheduler
    
    timer_res = assistant_scheduler.set_timer("Drink water", seconds=120)
    assert timer_res["success"] is True
    assert "job_id" in timer_res
    
    jobs = assistant_scheduler.list_reminders()
    assert any(j["id"] == timer_res["job_id"] for j in jobs)
    
    cancel_res = assistant_scheduler.cancel_reminder(timer_res["job_id"])
    assert cancel_res["success"] is True


def test_search_and_weather_tools():
    """Test weather lookup via Open-Meteo."""
    from backend.tools.search import get_weather
    
    weather = get_weather(location="London")
    assert weather["success"] is True
    assert "temperature_celsius" in weather
    assert "London" in weather["location"]
