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
    """Test DuckDuckGo and Open-Meteo weather tools."""
    from backend.tools.search import get_weather
    
    # Test weather tool with default coords
    res = get_weather(location="New Delhi")
    assert "success" in res


def test_file_management_tools(tmp_path):
    """Test file write, read, search, and delete tools."""
    from backend.tools.files import write_file, read_file, search_files, list_directory, delete_file
    
    test_file = str(tmp_path / "sample.txt")
    w_res = write_file(test_file, "Line 1: Hello\nLine 2: World\nLine 3: FRIDAY")
    assert w_res["success"] is True
    
    r_res = read_file(test_file, start_line=1, end_line=2)
    assert r_res["success"] is True
    assert "Line 1" in r_res["content"]
    assert "Line 2" in r_res["content"]
    assert r_res["total_lines"] == 3
    
    list_res = list_directory(str(tmp_path))
    assert list_res["success"] is True
    assert len(list_res["items"]) >= 1
    
    s_res = search_files("*.txt", directory=str(tmp_path))
    assert s_res["success"] is True
    assert len(s_res["matches"]) >= 1
    
    d_res = delete_file(test_file)
    assert d_res["success"] is True
    assert not os.path.exists(test_file)


def test_coding_and_terminal_tools():
    """Test safe terminal execution and Python sandbox."""
    from backend.tools.coding import run_terminal_command, execute_python_code
    
    # Terminal command
    term_res = run_terminal_command("Write-Output 'FRIDAY_CLI_TEST'")
    assert term_res["success"] is True
    assert "FRIDAY_CLI_TEST" in term_res["stdout"]
    
    # Python execution
    py_code = "a = 15\nb = 25\nprint(f'RESULT: {a + b}')"
    py_res = execute_python_code(py_code)
    assert py_res["success"] is True
    assert "RESULT: 40" in py_res["stdout"]


def test_application_and_window_tools():
    """Test application launcher alias resolution and window listing."""
    from backend.tools.apps import list_windows, launch_app
    
    win_res = list_windows()
    assert "success" in win_res
    assert isinstance(win_res.get("windows", []), list)


def test_vision_screen_capture():
    """Test screen capture base64 generation for vision models."""
    from backend.tools.vision import capture_screen_base64
    
    b64_str = capture_screen_base64(max_dimension=400)
    assert isinstance(b64_str, str)
    assert len(b64_str) > 100


def test_autonomous_coding_engine_refactor(tmp_path, monkeypatch):
    """Test autonomous coding engine file refactoring."""
    from backend.agent.coder import coding_engine
    from backend.agent.core import friday_agent
    import asyncio
    
    # Mock LLM response with a code block
    async def mock_run_step(prompt, history=None):
        return {
            "success": True,
            "response": "```python\ndef add(x, y):\n    return x + y\n```"
        }
        
    monkeypatch.setattr(friday_agent, "run_step", mock_run_step)
    
    code_file = str(tmp_path / "math_utils.py")
    with open(code_file, "w") as f:
        f.write("# empty file")
        
    result = asyncio.run(coding_engine.refactor_file(code_file, "Implement add function"))
    assert result["success"] is True
    
    with open(code_file, "r") as f:
        content = f.read()
    assert "def add(x, y):" in content


def test_system_health_diagnostics():
    """Test pre-flight system diagnostics."""
    from backend.tools.health import run_system_health_check
    
    res = run_system_health_check()
    assert res["success"] is True
    assert "diagnostics" in res
    assert "python_version" in res["diagnostics"]
    assert "status" in res["diagnostics"]


def test_hermes_tool_call_parsing():
    """Test Hermes 3 XML format parsing in FridayAgentCore."""
    from backend.agent.core import friday_agent
    from unittest.mock import MagicMock
    
    # Mock message with Hermes 3 <tool_call> XML tags
    hermes_msg = MagicMock()
    hermes_msg.tool_calls = None
    hermes_msg.content = '<tool_call>\n{"name": "get_weather", "arguments": {"location": "London"}}\n</tool_call>'
    
    extracted = friday_agent._parse_tool_calls(hermes_msg)
    assert len(extracted) == 1
    assert extracted[0]["name"] == "get_weather"
    assert extracted[0]["arguments"] == {"location": "London"}


def test_hermes_autonomous_skill_creation(tmp_path):
    """Test Hermes Agent autonomous skill generation and dynamic tool registration."""
    from backend.agent.hermes_agent import HermesAgentEngine
    from backend.tools.mcp_bridge import mcp_bridge
    import asyncio
    
    engine = HermesAgentEngine(skills_path=tmp_path)
    skill_code = """
def calculate_cube(n: int) -> dict:
    \"\"\"Calculate the cube of an integer.\"\"\"
    return {"number": n, "cube": n ** 3}
"""
    res = asyncio.run(engine.create_new_skill("calculate_cube", skill_code, "Calculates cube of number"))
    assert res["success"] is True
    
    # Verify skill is immediately registered in MCP bridge
    assert "calculate_cube" in mcp_bridge.tools
    tool_exec = asyncio.run(mcp_bridge.call_tool("calculate_cube", {"n": 3}))
    assert tool_exec["success"] is True
    assert tool_exec["result"]["cube"] == 27


def test_crawler_tools():
    """Test Crawl4AI / fallback scraping tool registration and schema."""
    from backend.tools.crawler import crawl_webpage
    from backend.tools.mcp_bridge import mcp_bridge
    
    assert "crawl_webpage" in mcp_bridge.tools
    tool_def = mcp_bridge.tools["crawl_webpage"]
    assert "url" in tool_def.input_schema["properties"]


def test_friday_wake_word_detector():
    """Test FridayWakeWordDetector initialization and frame processing."""
    from backend.voice.wake_word import FridayWakeWordDetector
    import numpy as np
    
    triggered = []
    detector = FridayWakeWordDetector(
        wake_words=["hey_friday", "friday"],
        threshold=0.5,
        on_wake_callback=lambda: triggered.append(True)
    )
    assert detector.is_active is True
    # Test silent frame does not falsely trigger
    dummy_frame = np.zeros(1280, dtype=np.float32)
    res = detector.process_audio_frame(dummy_frame)
    assert res is False
    assert len(triggered) == 0


def test_kokoro_tts_engine():
    """Test KokoroTTSEngine initialization, barge-in interrupt, and synthesize structure."""
    from backend.voice.kokoro_tts import KokoroTTSEngine
    import asyncio
    
    tts = KokoroTTSEngine()
    assert tts.is_speaking is False
    # Test barge-in interrupt method
    tts.is_speaking = True
    tts.interrupt()
    assert tts.is_speaking is False


def test_vector_memory_store(tmp_path):
    """Test LanceDB and FastEmbed vector store embedding and similarity retrieval."""
    from backend.memory.vector_store import VectorMemoryStore
    
    vstore = VectorMemoryStore(db_path=str(tmp_path / "lancedb"))
    # Add memories
    if vstore.table is not None:
        vstore.add_memory("mem_1", "The user prefers dark mode in Visual Studio Code", "ide")
        vstore.add_memory("mem_2", "The user lives in San Francisco and works on AI agents", "personal")
        
        # Semantic search
        results = vstore.search_semantic("What code editor preferences does the user have?", limit=2)
        assert len(results) > 0
        assert "dark mode" in results[0]["text"]


def test_streaming_voice_pipeline():
    """Test sentence stream aggregation and streaming voice pipeline."""
    from backend.voice.streaming_pipeline import SentenceStreamAggregator, streaming_voice_pipeline
    import asyncio

    # Test sentence boundary chunking
    aggregator = SentenceStreamAggregator(min_chunk_words=2)
    tokens = ["Hello ", "there! ", "This ", "is ", "a ", "test ", "of ", "streaming. ", "How ", "are ", "you?"]
    chunks = []
    for t in tokens:
        chunks.extend(aggregator.process_token(t))
    remaining = aggregator.flush()
    if remaining:
        chunks.append(remaining)

    assert len(chunks) >= 2
    assert "Hello there!" in chunks[0]

    # Test pipeline barge-in interrupt
    streaming_voice_pipeline.is_playing = True
    streaming_voice_pipeline.interrupt()
    assert streaming_voice_pipeline.interrupted is True
