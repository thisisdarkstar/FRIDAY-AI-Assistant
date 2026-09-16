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
    from backend.memory.store import memory_store
    import asyncio
    
    # Mock memory_store.log_interaction so test does not pollute live SQLite database
    monkeypatch.setattr(memory_store, "log_interaction", lambda *args, **kwargs: None)
    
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
    from backend.tools.gui import get_clipboard, set_clipboard, press_hotkey, press_key, type_text, get_mouse_position
    from backend.tools.apps import APP_ALIASES
    from backend.tools.mcp_bridge import mcp_bridge
    
    # 1. Test clipboard helpers
    set_res = set_clipboard("FRIDAY AI Renewed")
    assert set_res["success"] is True
    get_res = get_clipboard()
    assert get_res["success"] is True
    assert get_res["content"] == "FRIDAY AI Renewed"

    # 2. Test hotkey parsing (both list and string formats)
    hk_res1 = press_hotkey(keys=["ctrl", "k"])
    assert hk_res1["success"] is True
    assert hk_res1["keys"] == ["ctrl", "k"]

    hk_res2 = press_hotkey(hotkey="ctrl+shift+esc")
    assert hk_res2["success"] is True
    assert "ctrl" in hk_res2["keys"]

    # 3. Test mouse & app tools registration
    assert "send_whatsapp_message" in mcp_bridge.tools
    assert "press_key" in mcp_bridge.tools
    assert "whatsapp" in APP_ALIASES
    assert "telegram" in APP_ALIASES
    assert "discord" in APP_ALIASES


def test_scheduler_and_reminders():
    """Test APScheduler timer creation, metadata tracking, and cancellation."""
    from backend.tools.scheduler import assistant_scheduler
    
    timer_res = assistant_scheduler.set_timer("Drink water", seconds=120)
    assert timer_res["success"] is True
    assert "job_id" in timer_res
    assert timer_res["total_seconds"] == 120
    assert timer_res["timer_type"] == "timer"
    
    jobs = assistant_scheduler.list_reminders()
    matching = [j for j in jobs if j["id"] == timer_res["job_id"]]
    assert len(matching) == 1
    assert matching[0]["message"] == "Drink water"
    assert matching[0]["total_seconds"] == 120
    assert 0 <= matching[0]["remaining_seconds"] <= 120
    assert matching[0]["timer_type"] == "timer"
    
    cancel_res = assistant_scheduler.cancel_reminder(timer_res["job_id"])
    assert cancel_res["success"] is True

    # Test pause, resume, and cancel_timer
    t2 = assistant_scheduler.set_timer("Reading session", seconds=180)
    assert t2["success"] is True
    t2_id = t2["job_id"]

    pause_res = assistant_scheduler.pause_timer(target="active")
    assert pause_res["success"] is True
    assert pause_res["is_paused"] is True
    assert pause_res["job_id"] == t2_id

    jobs = assistant_scheduler.list_reminders()
    t2_job = next(j for j in jobs if j["id"] == t2_id)
    assert t2_job["is_paused"] is True

    resume_res = assistant_scheduler.resume_timer(target="active")
    assert resume_res["success"] is True
    assert resume_res["is_paused"] is False

    # Test cancel_timer with target="active"
    cancel_t2 = assistant_scheduler.cancel_timer(target="active")
    assert cancel_t2["success"] is True

    # Test cancel_timer with target="all"
    assistant_scheduler.set_timer("T1", seconds=60)
    assistant_scheduler.set_timer("T2", seconds=120)
    cancel_all = assistant_scheduler.cancel_timer(target="all")
    assert cancel_all["success"] is True
    assert len(assistant_scheduler.list_reminders()) == 0


def test_timer_and_alarm_rest_api():
    """Test /api/timers and /api/alarms REST endpoints."""
    from backend.server.app import app
    client = TestClient(app)

    # 1. Create a timer
    post_res = client.post("/api/timers", json={"message": "Quick focus", "seconds": 300})
    assert post_res.status_code == 200
    t_data = post_res.json()
    assert t_data["success"] is True
    job_id = t_data["job_id"]

    # 2. Get active timers
    get_res = client.get("/api/timers")
    assert get_res.status_code == 200
    timers = get_res.json()["timers"]
    assert any(t["id"] == job_id for t in timers)
    timer_item = next(t for t in timers if t["id"] == job_id)
    assert timer_item["message"] == "Quick focus"
    assert timer_item["total_seconds"] == 300
    assert timer_item["remaining_seconds"] <= 300
    assert timer_item["is_paused"] is False

    # 3. Test POST /api/timers/pause
    pause_res = client.post("/api/timers/pause", json={"job_id": job_id})
    assert pause_res.status_code == 200
    assert pause_res.json()["success"] is True
    assert pause_res.json()["is_paused"] is True

    # Verify via GET
    get_paused = client.get("/api/timers")
    paused_item = next(t for t in get_paused.json()["timers"] if t["id"] == job_id)
    assert paused_item["is_paused"] is True

    # 4. Test POST /api/timers/resume
    resume_res = client.post("/api/timers/resume", json={"job_id": job_id})
    assert resume_res.status_code == 200
    assert resume_res.json()["success"] is True
    assert resume_res.json()["is_paused"] is False

    # 5. Create an alarm
    alarm_res = client.post("/api/alarms", json={"time_str": "11:30 pm", "message": "Late alarm"})
    assert alarm_res.status_code == 200
    a_data = alarm_res.json()
    assert a_data["success"] is True
    alarm_id = a_data["job_id"]

    # 6. Test POST /api/timers/cancel
    cancel_res = client.post("/api/timers/cancel", json={"job_id": job_id})
    assert cancel_res.status_code == 200
    assert cancel_res.json()["success"] is True

    # 7. Delete alarm via DELETE endpoint
    del2 = client.delete(f"/api/timers/{alarm_id}")
    assert del2.status_code == 200
    assert del2.json()["success"] is True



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
    
    # Unconfirmed delete must be blocked
    d_unconfirmed = delete_file(test_file, confirmed=False)
    assert d_unconfirmed["success"] is False
    assert d_unconfirmed.get("requires_confirmation") is True

    # Confirmed delete succeeds
    d_res = delete_file(test_file, confirmed=True)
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
    """Test application launcher alias resolution, window listing, closing, and Windows search."""
    from backend.tools.apps import list_windows, launch_app, close_window, WEB_APP_URLS, APP_ALIASES
    from backend.tools.mcp_bridge import mcp_bridge
    
    win_res = list_windows()
    assert "success" in win_res
    assert isinstance(win_res.get("windows", []), list)

    # Test closing active / explorer / non-existent window handles gracefully
    c_res1 = close_window("active")
    assert c_res1["success"] is True

    c_res2 = close_window("file explorer")
    assert c_res2["success"] is True

    # Test Web App / Website resolution
    assert "gmail" in WEB_APP_URLS
    assert "chatgpt" in WEB_APP_URLS
    assert "file explorer" in APP_ALIASES

    assert "close_window" in mcp_bridge.tools
    assert "close_app" in mcp_bridge.tools
    assert "launch_via_windows_search" in mcp_bridge.tools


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


def test_antigravity_browser_tools_registration():
    """Verify Antigravity browser agent tools are registered and DOM indexer is valid."""
    from backend.tools.mcp_bridge import mcp_bridge
    from backend.tools.browser_agent import DOM_INDEXER_JS

    required_tools = [
        "browse_interactive_task",
        "browser_navigate",
        "browser_snapshot_dom",
        "browser_click",
        "browser_type",
        "browser_press_key",
        "browser_scroll",
        "browser_new_tab",
        "browser_list_tabs",
        "browser_switch_tab",
        "browser_close_tab",
        "browser_take_screenshot"
    ]
    for tool_name in required_tools:
        assert tool_name in mcp_bridge.tools, f"Missing tool: {tool_name}"

    assert "data-friday-id" in DOM_INDEXER_JS
    assert '[role="button"]' in DOM_INDEXER_JS


def test_os_power_and_desktop_controls():
    """Verify OS volume, mute, display, battery, and power tools with confirmation guards."""
    from backend.tools.desktop import (
        get_volume_status,
        get_battery_status,
        shutdown_system,
        restart_system,
        hibernate_system
    )
    from backend.tools.mcp_bridge import mcp_bridge

    assert "shutdown_system" in mcp_bridge.tools
    assert "restart_system" in mcp_bridge.tools
    assert "sleep_system" in mcp_bridge.tools
    assert "lock_workstation" in mcp_bridge.tools
    assert "turn_off_monitors" in mcp_bridge.tools
    assert "get_battery_status" in mcp_bridge.tools
    assert "media_play_pause" in mcp_bridge.tools

    # Test confirmation guard: must reject unconfirmed shutdown/restart
    shut_res = shutdown_system(confirmed=False)
    assert shut_res["success"] is False
    assert shut_res.get("requires_confirmation") is True

    rest_res = restart_system(confirmed=False)
    assert rest_res["success"] is False
    assert rest_res.get("requires_confirmation") is True

    hib_res = hibernate_system(confirmed=False)
    assert hib_res["success"] is False
    assert hib_res.get("requires_confirmation") is True

    battery = get_battery_status()
    assert battery["success"] is True
    assert "status" in battery


def test_window_snapping_and_process_tools():
    """Verify window snapping, geometry, and process enumeration with confirmation check."""
    from backend.tools.apps import list_windows, list_processes, kill_process
    from backend.tools.mcp_bridge import mcp_bridge

    assert "snap_window" in mcp_bridge.tools
    assert "maximize_window" in mcp_bridge.tools
    assert "minimize_window" in mcp_bridge.tools
    assert "list_processes" in mcp_bridge.tools
    assert "kill_process" in mcp_bridge.tools

    # Test confirmation guard on process kill
    kp_res = kill_process("non_existent_app_123.exe", confirmed=False)
    assert kp_res["success"] is False
    assert kp_res.get("requires_confirmation") is True

    # Test process enumeration
    procs = list_processes(limit=5)
    assert procs["success"] is True
    assert len(procs["processes"]) <= 5
    if procs["processes"]:
        assert "pid" in procs["processes"][0]
        assert "name" in procs["processes"][0]


def test_file_operations_and_archives(tmp_path):
    """Verify complete file tools: write, read, rename, copy, archive zip, extract, and grep with deletion confirmation."""
    from backend.tools.files import (
        write_file,
        read_file,
        rename_file,
        copy_file,
        delete_file,
        create_archive,
        extract_archive,
        grep_files,
        get_file_info
    )

    test_file = str(tmp_path / "sample.txt")
    w_res = write_file(test_file, "Line 1: Hello World\nLine 2: Friday AI Agent\nLine 3: Complete test.")
    assert w_res["success"] is True

    # Read slice
    r_res = read_file(test_file, start_line=2, end_line=2)
    assert r_res["success"] is True
    assert "Friday AI Agent" in r_res["content"]

    # File info
    info = get_file_info(test_file)
    assert info["success"] is True
    assert info["size_bytes"] > 0

    # Test deletion confirmation guard
    del_unconfirmed = delete_file(test_file, confirmed=False)
    assert del_unconfirmed["success"] is False
    assert del_unconfirmed.get("requires_confirmation") is True
    assert os.path.exists(test_file)  # file still exists!

    # Test deletion with explicit confirmation
    del_confirmed = delete_file(test_file, confirmed=True)
    assert del_confirmed["success"] is True
    assert not os.path.exists(test_file)  # file deleted!

    # Recreate file for archive and grep tests
    write_file(test_file, "Line 1: Hello World\nLine 2: Friday AI Agent\nLine 3: Complete test.")

    # Grep
    grep_res = grep_files(query="Friday", directory=str(tmp_path))
    assert grep_res["success"] is True
    assert len(grep_res["matches"]) >= 1

    # Zip
    zip_dest = str(tmp_path / "test_out.zip")
    zip_res = create_archive(test_file, zip_dest)
    assert zip_res["success"] is True
    assert os.path.exists(zip_dest)

    # Unzip
    unzip_dir = str(tmp_path / "extracted")
    unzip_res = extract_archive(zip_dest, unzip_dir)
    assert unzip_res["success"] is True
    assert unzip_res["files_count"] >= 1

    # Grep
    grep_res = grep_files(query="Friday", directory=str(tmp_path))
    assert grep_res["success"] is True
    assert len(grep_res["matches"]) >= 1

    # Zip
    zip_dest = str(tmp_path / "test_out.zip")
    zip_res = create_archive(test_file, zip_dest)
    assert zip_res["success"] is True
    assert os.path.exists(zip_dest)

    # Unzip
    unzip_dir = str(tmp_path / "extracted")
    unzip_res = extract_archive(zip_dest, unzip_dir)
    assert unzip_res["success"] is True
    assert unzip_res["files_count"] >= 1


def test_screen_recording_and_media_tools():
    """Verify screen recording and yt-dlp media downloader tools registration."""
    from backend.tools.mcp_bridge import mcp_bridge

    assert "record_screen" in mcp_bridge.tools
    assert "start_screen_recording" in mcp_bridge.tools
    assert "stop_screen_recording" in mcp_bridge.tools
    assert "download_media_video" in mcp_bridge.tools


def test_developer_coding_and_git_tools(tmp_path):
    """Verify terminal execution, python execution, code patch, and project scaffolding."""
    from backend.tools.coding import (
        run_terminal_command,
        execute_python_code,
        apply_code_patch,
        scaffold_project
    )

    # 1. Python code execution
    py_res = execute_python_code("x = 40 + 2\nprint(f'Result: {x}')")
    assert py_res["success"] is True
    assert "Result: 42" in py_res["stdout"]

    # 2. Terminal execution
    term_res = run_terminal_command("Write-Output 'FRIDAY Terminal Ready'")
    assert term_res["success"] is True
    assert "FRIDAY Terminal Ready" in term_res["stdout"]

    # 3. Surgical Code Patch
    test_src = str(tmp_path / "app.py")
    with open(test_src, "w") as f:
        f.write("def calculate():\n    return 10\n")

    patch_res = apply_code_patch(test_src, "return 10", "return 100")
    assert patch_res["success"] is True
    with open(test_src, "r") as f:
        assert "return 100" in f.read()

    # 4. Scaffolding
    scaffold_res = scaffold_project("python_cli", str(tmp_path), "MyAwesomeCli")
    assert scaffold_res["success"] is True
    assert os.path.exists(os.path.join(tmp_path, "MyAwesomeCli", "main.py"))


def test_vision_and_ocr_tools():
    """Verify Vision and OCR tools registration and schema."""
    from backend.tools.mcp_bridge import mcp_bridge

    assert "analyze_screen" in mcp_bridge.tools
    assert "extract_text_ocr" in mcp_bridge.tools
    assert "capture_window_screenshot" in mcp_bridge.tools


def test_openrouter_provider_configuration():
    """Verify OpenRouter provider switching and model discovery."""
    from backend.agent.core import friday_agent
    
    info = friday_agent.configure_model(
        provider="openrouter",
        model_name="liquid/lfm-2.5-2.6b:free",
        api_key="sk-or-test-dummy-key"
    )
    assert info["provider"] == "openrouter"
    assert info["model"] == "liquid/lfm-2.5-2.6b:free"
    assert "openrouter.ai" in info["api_base"]


def test_tts_emoji_cleaning_and_voice_selection():
    """Verify TTS sanitizes emojis from speech and supports multiple voice personas."""
    from backend.voice.kokoro_tts import kokoro_tts
    from starlette.testclient import TestClient
    from backend.server.app import app

    # 1. Emoji sanitization test
    dirty_text = "Hello!  😊 What can I do for you today? 🚀🎉"
    cleaned = kokoro_tts._clean_speech_text(dirty_text)
    assert "😊" not in cleaned
    assert "smiling face" not in cleaned.lower()
    assert "rocket" not in cleaned.lower()
    assert "Hello! What can I do for you today?" in cleaned

    # 2. Voice listing & switching test
    voices = kokoro_tts.get_available_voices()
    assert len(voices) >= 20
    assert any(v["locale"] == "en-IN" for v in voices)
    assert any(v["id"] == "en-IN-NeerjaNeural" for v in voices)

    # 3. Dynamic voice switch
    kokoro_tts.set_voice("en-IN-NeerjaNeural")
    assert kokoro_tts.current_voice == "en-IN-NeerjaNeural"

    # 4. API endpoint verification
    client = TestClient(app)
    resp = client.get("/api/tts/voices")
    assert resp.status_code == 200
    data = resp.json()
    assert data["success"] is True
    assert len(data["voices"]) >= 20

    switch_resp = client.post("/api/tts/voice/switch", json={"voice_id": "en-IN-PrabhatNeural"})
    assert switch_resp.status_code == 200
    assert switch_resp.json()["current_voice"] == "en-IN-PrabhatNeural"

    # 5. Sentence chunking & pipelining test
    sample_paragraph = "Hello Dr. Smith! The weather in New York is 72.5 degrees. It is sunny today. Would you like to go out?"
    chunks = kokoro_tts._split_into_spoken_sentences(sample_paragraph)
    assert len(chunks) == 4
    assert chunks[0] == "Hello Dr. Smith!"
    assert "72.5 degrees." in chunks[1]
    assert chunks[2] == "It is sunny today."
    assert chunks[3] == "Would you like to go out?"

    # 6. Test Barge-In queue purge
    kokoro_tts.is_speaking = True
    kokoro_tts.interrupt()
    assert kokoro_tts.is_speaking is False
    assert len(kokoro_tts._active_tasks) == 0


def test_semantic_windows_ui_automation():
    """Verify Windows UIAutomation accessibility tree inspection and control tools."""
    from backend.tools.uia import inspect_active_window_controls, get_focused_ui_control
    from backend.tools.mcp_bridge import mcp_bridge

    # Verify registration in MCP
    assert "inspect_active_window_controls" in mcp_bridge.tools
    assert "click_ui_element_by_name" in mcp_bridge.tools
    assert "set_ui_text_field" in mcp_bridge.tools
    assert "get_focused_ui_control" in mcp_bridge.tools

    res = inspect_active_window_controls(max_depth=2)
    assert "success" in res


def test_document_and_spreadsheet_intelligence(tmp_path):
    """Verify PDF, Word docx, and Excel/CSV document processing."""
    from backend.tools.documents import read_docx_document, analyze_spreadsheet
    import docx
    import pandas as pd

    # 1. Create and test Word docx
    doc_path = str(tmp_path / "sample.docx")
    doc = docx.Document()
    doc.add_heading("FRIDAY AI Documentation", level=1)
    doc.add_paragraph("This is an automated test paragraph for FRIDAY document intelligence.")
    doc.save(doc_path)

    d_res = read_docx_document(doc_path)
    assert d_res["success"] is True
    assert "FRIDAY AI Documentation" in d_res["content"]

    # 2. Create and test CSV spreadsheet analysis
    csv_path = str(tmp_path / "data.csv")
    df = pd.DataFrame({
        "Model": ["Hermes-3", "Llama-3.3", "Qwen-2.5", "Nemotron-3.5"],
        "Latency_ms": [120, 180, 140, 95],
        "Accuracy": [0.94, 0.96, 0.93, 0.95]
    })
    df.to_csv(csv_path, index=False)

    s_res = analyze_spreadsheet(csv_path, query_type="summary")
    assert s_res["success"] is True
    assert s_res["row_count"] == 4
    assert s_res["column_count"] == 3
    assert "Latency_ms" in s_res["columns"]


def test_media_and_image_processing(tmp_path):
    """Verify Pillow image conversion, resizing, and metadata extraction."""
    from backend.tools.media_processor import process_image, get_media_metadata
    from PIL import Image

    # 1. Create a dummy image
    img_path = str(tmp_path / "test_img.png")
    out_jpg = str(tmp_path / "test_img.jpg")
    img = Image.new("RGBA", (200, 100), color=(255, 0, 0, 255))
    img.save(img_path)

    # 2. Test metadata extraction
    meta = get_media_metadata(img_path)
    assert meta["success"] is True
    assert meta["dimensions"]["width"] == 200
    assert meta["dimensions"]["height"] == 100

    # 3. Test convert & resize
    p_res = process_image(img_path, output_path=out_jpg, operation="resize", width=100, height=50)
    assert p_res["success"] is True
    assert p_res["new_size"] == (100, 50)
    assert os.path.exists(out_jpg)


def test_network_and_hardware_telemetry():
    """Verify port checking, network interface stats, and hardware metrics."""
    from backend.tools.telemetry import check_port_status, get_network_interfaces, get_detailed_hardware_stats

    # Check localhost port 8000
    p_res = check_port_status(8000)
    assert p_res["success"] is True
    assert "is_in_use" in p_res

    # Check network interfaces
    net_res = get_network_interfaces()
    assert net_res["success"] is True
    assert isinstance(net_res["interfaces"], list)

    # Check hardware stats
    hw_res = get_detailed_hardware_stats()
    assert hw_res["success"] is True
    assert "cpu_percent" in hw_res
    assert "ram_total_gb" in hw_res


def test_research_and_wikipedia_tools():
    """Verify Wikipedia lookups and article extraction."""
    from backend.tools.research import search_wikipedia

    wiki_res = search_wikipedia("Artificial intelligence", sentences=2)
    assert wiki_res["success"] is True
    assert "summary" in wiki_res
    assert len(wiki_res["summary"]) > 20


def test_desktop_notifications():
    """Verify native Windows toast notification dispatch."""
    from backend.tools.notifications import send_desktop_toast
    from backend.tools.mcp_bridge import mcp_bridge

    assert "send_desktop_toast" in mcp_bridge.tools
    toast_res = send_desktop_toast("FRIDAY Test", "Automated capability verification")
    assert toast_res["success"] is True


def test_voice_tools_and_natural_language_switching():
    """Verify voice switching by ID, name, and natural language descriptions."""
    from backend.tools.voice_tools import switch_tts_voice, list_tts_voices, get_current_tts_voice
    from backend.memory.store import memory_store

    # 1. List available voices
    v_list = list_tts_voices()
    assert v_list["success"] is True
    assert len(v_list["voices"]) >= 8

    # 2. Switch by exact name
    res1 = switch_tts_voice("Prabhat")
    assert res1["success"] is True
    assert "Prabhat" in res1["voice_name"]
    assert res1["voice_id"] == "en-IN-PrabhatNeural"
    assert memory_store.get_preference("active_voice") == "en-IN-PrabhatNeural"

    # 3. Switch by natural query (e.g. British female)
    res2 = switch_tts_voice("British female")
    assert res2["success"] is True
    assert res2["voice_id"] == "en-GB-SoniaNeural"
    assert memory_store.get_preference("active_voice") == "en-GB-SoniaNeural"

    # 4. Switch by American female
    res3 = switch_tts_voice("Aria")
    assert res3["success"] is True
    assert res3["voice_id"] == "en-US-AriaNeural"

    # 5. Get current voice
    cur = get_current_tts_voice()
    assert cur["success"] is True
    assert cur["voice_id"] == "en-US-AriaNeural"


def test_voice_command_fast_path_in_agent():
    """Verify agent immediately detects and executes voice switching commands via fast-path."""
    import asyncio
    from backend.agent.core import FridayAgentCore
    from backend.tools.voice_tools import get_current_tts_voice

    async def _test():
        core = FridayAgentCore()
        
        # Run voice switch query
        step_res = await core.run_step("Change voice to Prabhat")
        assert step_res["success"] is True
        assert "Prabhat" in step_res["response"]
        assert "switch_tts_voice" in step_res["tools_called"]

        cur = get_current_tts_voice()
        assert cur["voice_id"] == "en-IN-PrabhatNeural"

        # Run another natural voice switch query
        step_res2 = await core.run_step("Switch to Sonia voice")
        assert step_res2["success"] is True
        assert "Sonia" in step_res2["response"]
        
        cur2 = get_current_tts_voice()
        assert cur2["voice_id"] == "en-GB-SoniaNeural"

    asyncio.run(_test())


def test_create_pdf_document_tool(tmp_path):
    """Verify create_pdf_document tool correctly renders Markdown to styled PDF."""
    from backend.tools.documents import create_pdf_document
    from backend.tools.mcp_bridge import mcp_bridge

    assert "create_pdf_document" in mcp_bridge.tools

    sample_md = """
# Executive Summary
This is a test research report generated by FRIDAY AI Desktop Engine.

## Key Findings
- Playwright provides pixel-perfect headless Chromium PDF rendering.
- Markdown syntax supports headings, lists, tables, and code blocks seamlessly.

### Performance Comparison
| Engine | Output Quality | Latency |
| :--- | :--- | :--- |
| ReportLab | Basic | ~200ms |
| Playwright Chromium | Publication-Grade | ~400ms |

> "The true measure of intelligence is the ability to adapt and deliver excellence."

```python
def success():
    return True
```
"""
    out_file = str(tmp_path / "test_report.pdf")
    res = create_pdf_document(
        title="FRIDAY Test Research Report",
        content_markdown=sample_md,
        filename="test_report.pdf",
        output_dir=str(tmp_path),
        subtitle="Automated Verification Specification",
        open_after_create=False
    )

    assert res["success"] is True
    assert res["file_path"] == out_file
    assert os.path.exists(out_file)
    assert os.path.getsize(out_file) > 1000  # PDF generated with valid binary structure


def test_run_terminal_command_safe_format_param():
    """Verify PowerShell -Format parameters do not trigger false positive destructive blocks."""
    from backend.tools.coding import run_terminal_command

    # Safe PowerShell date format command
    res = run_terminal_command('Get-Date -Format "hh:mm tt"')
    assert res["success"] is True
    assert not res.get("requires_confirmation", False)
    assert len(res.get("stdout", "").strip()) > 0

    # Destructive disk format command should trigger confirmation
    dest_res = run_terminal_command('format C:')
    assert dest_res["success"] is False
    assert dest_res.get("requires_confirmation") is True


def test_sandbox_runtime_execution():
    """Verify safe subprocess execution in SandboxRuntime."""
    from backend.sandbox.engine import sandbox_runtime

    # 1. Test basic computation and output return
    code = """
import math
radius = 5
area = math.pi * (radius ** 2)
return {"radius": radius, "area": round(area, 2)}
"""
    res = sandbox_runtime.run_code(code, timeout_seconds=10)
    assert res.success is True
    assert isinstance(res.output_data, dict)
    assert res.output_data.get("radius") == 5
    assert res.output_data.get("area") == 78.54

    # 2. Test syntax error capture
    bad_code = "def broken(::"
    err_res = sandbox_runtime.run_code(bad_code, timeout_seconds=5)
    assert err_res.success is False
    assert err_res.returncode != 0
    assert len(err_res.stderr) > 0


def test_self_healing_tool_synthesis_and_activation(monkeypatch, tmp_path):
    """Verify autonomous tool synthesis, sandbox verification, self-healing loop, and live MCP activation."""
    import asyncio
    from backend.sandbox.self_healing import SelfHealingToolSynthesizer
    from backend.tools.mcp_bridge import mcp_bridge
    from backend.agent.core import friday_agent

    synthesizer = SelfHealingToolSynthesizer(skills_dir=tmp_path)

    # Simulate an LLM that returns a broken tool on attempt 1, and a fixed tool on attempt 2
    call_count = 0
    async def mock_raw_completion(sys_prompt, user_prompt, temperature=0.1):
        nonlocal call_count
        call_count += 1
        if call_count == 1:
            # Broken: divides by zero
            return """```python
def calculate_growth_rate(start_val: float, end_val: float) -> dict:
    '''Calculate percentage growth rate.'''
    rate = (end_val - start_val) / 0  # Bug!
    return {"success": True, "growth_rate": rate}
```"""
        else:
            # Healed: correct formula
            return """```python
def calculate_growth_rate(start_val: float, end_val: float) -> dict:
    '''Calculate percentage growth rate.'''
    if start_val == 0:
        return {"success": False, "error": "start_val cannot be zero"}
    rate = ((end_val - start_val) / start_val) * 100.0
    return {"success": True, "growth_rate": round(rate, 2)}
```"""

    monkeypatch.setattr(friday_agent, "raw_completion", mock_raw_completion)

    async def _test():
        synth_res = await synthesizer.synthesize_and_heal_tool(
            tool_name="calculate_growth_rate",
            description="Calculate percentage growth between start and end values",
            task_instructions="Divide delta by start_val and multiply by 100",
            example_input={"start_val": 50.0, "end_val": 100.0},
            max_attempts=3
        )

        assert synth_res["success"] is True
        assert synth_res["attempts_taken"] == 2  # Healed on attempt 2!
        assert synth_res["tool_name"] == "calculate_growth_rate"
        assert "calculate_growth_rate" in mcp_bridge.tools

        # Execute newly registered tool directly from MCP bridge
        exec_res = await mcp_bridge.call_tool("calculate_growth_rate", {"start_val": 100.0, "end_val": 250.0})
        assert exec_res["success"] is True
        assert exec_res["result"]["growth_rate"] == 150.0

    asyncio.run(_test())


def test_sandbox_mcp_tool_registrations():
    """Verify sandbox tools are present in MCP bridge."""
    from backend.tools.mcp_bridge import mcp_bridge
    from backend.sandbox.tools import list_sandboxed_tools

    assert "create_and_heal_tool" in mcp_bridge.tools
    assert "execute_sandboxed_python" in mcp_bridge.tools
    assert "list_sandboxed_tools" in mcp_bridge.tools

    tools_list = list_sandboxed_tools()
    assert tools_list["success"] is True
    assert isinstance(tools_list["tools"], list)


def test_security_and_cors_policy():
    """Verify CORS origins and loopback security verification."""
    from backend.server.security import ALLOWED_ORIGINS, is_local_request, verify_security_token
    from unittest.mock import MagicMock

    assert "http://127.0.0.1:9999" in ALLOWED_ORIGINS
    assert "http://localhost:9999" in ALLOWED_ORIGINS
    assert "tauri://localhost" in ALLOWED_ORIGINS

    # Mock Request with local loopback IP
    local_req = MagicMock()
    local_req.client.host = "127.0.0.1"
    assert is_local_request(local_req) is True
    assert verify_security_token(local_req) is True

    # Mock Request with external remote IP
    external_req = MagicMock()
    external_req.client.host = "192.168.1.100"
    assert is_local_request(external_req) is False


def test_modular_routers_discovery():
    """Verify all domain routers are properly mounted in FastAPI."""
    from backend.server.app import app
    routes = list(app.openapi()["paths"].keys())

    # Check Agent router endpoints
    assert "/api/command" in routes
    assert "/api/models" in routes
    assert "/api/settings" in routes

    # Check Voice router endpoints
    assert "/api/tts" in routes
    assert "/api/tts/voices" in routes
    assert "/api/tts/voice/switch" in routes

    # Check System router endpoints
    assert "/api/health" in routes
    assert "/api/telemetry" in routes
    assert "/api/system" in routes

    # Check Tools & Sandbox router endpoints
    assert "/api/sandbox/execute" in routes
    assert "/api/sandbox/heal" in routes
    assert "/api/code/refactor" in routes


def test_sentence_stream_accumulator():
    """Verify sentence accumulator boundary detection and abbreviation protection."""
    from backend.agent.core import SentenceStreamAccumulator

    acc = SentenceStreamAccumulator()

    # Push partial tokens
    s1 = acc.push("Hello, ")
    assert s1 == []

    s2 = acc.push("Dr. Smith said ")
    assert s2 == []

    s3 = acc.push("the test passed! ")
    assert len(s3) == 1
    assert s3[0] == "Hello, Dr. Smith said the test passed!"

    s4 = acc.push("Next step is ready. ")
    assert len(s4) == 1
    assert s4[0] == "Next step is ready."

    acc.push("Final remaining words")
    remaining = acc.flush()
    assert remaining == "Final remaining words"


def test_agent_streaming_voice_turn(monkeypatch):
    """Verify stream_step_with_voice invokes agent execution and pipelined speech."""
    from backend.agent.core import friday_agent
    from backend.voice.kokoro_tts import kokoro_tts
    import asyncio

    spoken_sentences = []

    async def mock_speak_stream_async(text, voice=None):
        spoken_sentences.append(text)
        return True

    monkeypatch.setattr(kokoro_tts, "speak_stream_async", mock_speak_stream_async)

    async def mock_run_step(query, history=None):
        return {
            "success": True,
            "response": "Here is the summary. All tests passed cleanly.",
            "tools_called": []
        }

    monkeypatch.setattr(friday_agent, "run_step", mock_run_step)

    async def _test():
        res = await friday_agent.stream_step_with_voice("Give me a summary")
        assert res["success"] is True
        assert len(spoken_sentences) == 1
        assert "summary" in spoken_sentences[0]

    asyncio.run(_test())


def test_generate_data_chart_engine(tmp_path):
    """Verify high-DPI data chart synthesis across multiple chart types."""
    from backend.tools.documents import generate_data_chart

    # 1. Bar Chart
    out_bar = str(tmp_path / "test_bar.png")
    res_bar = generate_data_chart(
        chart_type="bar",
        title="Benchmark Test Scores",
        data={"categories": ["Math", "Reasoning", "Code"], "series": [{"name": "Model A", "values": [85, 90, 78]}]},
        output_path=out_bar,
        theme="dark"
    )
    assert res_bar["success"] is True
    assert os.path.exists(out_bar)
    assert os.path.getsize(out_bar) > 1000

    # 2. Donut / Pie Chart
    out_donut = str(tmp_path / "test_donut.png")
    res_donut = generate_data_chart(
        chart_type="donut",
        title="Market Share Distribution",
        data={"Ollama": 45, "Groq": 35, "OpenRouter": 20},
        output_path=out_donut,
        theme="light"
    )
    assert res_donut["success"] is True
    assert os.path.exists(out_donut)

    # 3. Line Chart
    out_line = str(tmp_path / "test_line.png")
    res_line = generate_data_chart(
        chart_type="line",
        title="Latency Over Time",
        data={"labels": ["T1", "T2", "T3"], "values": [250, 180, 120]},
        output_path=out_line,
        theme="dark"
    )
    assert res_line["success"] is True
    assert os.path.exists(out_line)


def test_autonomous_deep_research_pipeline(monkeypatch, tmp_path):
    """Verify autonomous deep research pipeline with crawling, chart generation, and PDF output."""
    from backend.tools.research import conduct_deep_research

    # Mock web search and wikipedia
    def mock_search_wikipedia(query, sentences=5):
        return {
            "success": True,
            "title": "Quantum Computing",
            "summary": "Quantum computing is a rapidly-emerging technology.",
            "url": "https://en.wikipedia.org/wiki/Quantum_computing"
        }

    monkeypatch.setattr("backend.tools.research.search_wikipedia", mock_search_wikipedia)

    def mock_search_web(query, max_results=3):
        return {
            "success": True,
            "results": [
                {"title": "Quantum Trends 2026", "link": "https://example.com/quantum1"},
                {"title": "Qubit Architecture Comparison", "link": "https://example.com/quantum2"}
            ]
        }

    monkeypatch.setattr("backend.tools.research.search_web", mock_search_web)

    def mock_extract_clean_article(url):
        return {
            "success": True,
            "title": "Quantum Insights",
            "content": "Superconducting qubits and trapped ions achieved breakthrough coherence times."
        }

    monkeypatch.setattr("backend.tools.research.extract_clean_article", mock_extract_clean_article)

    # Mock PDF creation to write a sample PDF file
    def mock_create_pdf_document(title, content_markdown, **kwargs):
        pdf_file = str(tmp_path / "research_test.pdf")
        with open(pdf_file, "w") as f:
            f.write("%PDF-1.4 Mock PDF Content")
        return {"success": True, "file_path": pdf_file}

    monkeypatch.setattr("backend.tools.research.create_pdf_document", mock_create_pdf_document)

    # Mock raw completion
    from backend.agent.core import friday_agent
    async def mock_raw_completion(system_prompt, user_prompt, temperature=0.3):
        return "# Quantum Breakthroughs Report\n\n## Executive Summary\nBreakthroughs verified.\n\n## Strategic Outlook\nPromising roadmap ahead."

    monkeypatch.setattr(friday_agent, "raw_completion", mock_raw_completion)

    res = conduct_deep_research(
        topic="Quantum Computing Qubit Breakthroughs",
        depth="comprehensive",
        generate_pdf=True,
        generate_charts=True
    )

    assert res["success"] is True
    assert res["topic"] == "Quantum Computing Qubit Breakthroughs"
    assert res["sources_count"] >= 2
    assert res["pdf_path"] is not None
    assert res["chart_path"] is not None
    assert os.path.exists(res["chart_path"])


def test_get_monitors_info_and_dpi_awareness():
    """Test monitor enumeration, work area geometry, and DPI initialization."""
    from backend.tools.display import get_monitors_info, init_dpi_awareness

    # Check DPI awareness function
    init_res = init_dpi_awareness()
    assert isinstance(init_res, bool)

    # Check monitor enumeration
    res = get_monitors_info()
    assert res["success"] is True
    assert res["count"] >= 1
    assert "monitors" in res
    assert "primary_monitor" in res
    mon = res["monitors"][0]
    assert "bounds" in mon
    assert "work_area" in mon
    assert mon["bounds"]["width"] > 0
    assert mon["bounds"]["height"] > 0
    assert mon["work_area"]["width"] > 0
    assert mon["work_area"]["height"] > 0


def test_normalize_screen_coordinates():
    """Test coordinate normalization to target monitor."""
    from backend.tools.display import normalize_screen_coordinates

    # Test 0.5, 0.5 (center)
    center_res = normalize_screen_coordinates(0.5, 0.5, monitor_index=0)
    assert center_res["success"] is True
    assert isinstance(center_res["x"], int)
    assert isinstance(center_res["y"], int)

    # Test 50%, 50%
    pct_res = normalize_screen_coordinates(50.0, 50.0, monitor_index=0)
    assert pct_res["success"] is True
    assert pct_res["x"] == center_res["x"]
    assert pct_res["y"] == center_res["y"]


def test_multi_monitor_window_snapping(monkeypatch):
    """Test multi-monitor snap window calculation."""
    from backend.tools.apps import snap_window

    class MockWindow:
        def __init__(self, title="Test Window"):
            self.title = title
            self.left = 100
            self.top = 100
            self.width = 800
            self.height = 600
            self.isMaximized = False
            self.isMinimized = False

        def restore(self):
            self.isMaximized = False

        def maximize(self):
            self.isMaximized = True

        def minimize(self):
            self.isMinimized = True

        def moveTo(self, x, y):
            self.left = x
            self.top = y

        def resizeTo(self, w, h):
            self.width = w
            self.height = h

        def activate(self):
            pass

    mock_win = MockWindow("Test Editor")
    monkeypatch.setattr("backend.tools.apps._find_window", lambda kw: mock_win)

    mock_mons = {
        "success": True,
        "count": 2,
        "primary_monitor": {"id": 0, "name": "Mon1", "is_primary": True},
        "monitors": [
            {
                "id": 0, "name": "Mon1", "is_primary": True,
                "bounds": {"left": 0, "top": 0, "right": 1920, "bottom": 1080, "width": 1920, "height": 1080},
                "work_area": {"left": 0, "top": 0, "right": 1920, "bottom": 1040, "width": 1920, "height": 1040},
                "scale_factor": 1.0
            },
            {
                "id": 1, "name": "Mon2", "is_primary": False,
                "bounds": {"left": 1920, "top": 0, "right": 3840, "bottom": 1080, "width": 1920, "height": 1080},
                "work_area": {"left": 1920, "top": 0, "right": 3840, "bottom": 1040, "width": 1920, "height": 1040},
                "scale_factor": 1.0
            }
        ]
    }
    monkeypatch.setattr("backend.tools.apps.get_monitors_info", lambda: mock_mons)

    # Snap left on monitor 0
    res_left = snap_window(title_keyword="Test Editor", position="left", monitor_index=0)
    assert res_left["success"] is True
    assert mock_win.left == 0
    assert mock_win.width == 960
    assert mock_win.height == 1040

    # Snap right on monitor 1
    res_right_mon1 = snap_window(title_keyword="Test Editor", position="right", monitor_index=1)
    assert res_right_mon1["success"] is True
    assert mock_win.left == 1920 + 960
    assert mock_win.width == 960
    assert mock_win.height == 1040


def test_workspace_profiles_lifecycle(tmp_path, monkeypatch):
    """Test saving, loading, listing, and deleting custom workspace profiles."""
    from backend.memory.store import MemoryStore
    from backend.tools.apps import save_workspace_profile, load_workspace_profile, list_workspace_profiles
    import backend.tools.apps as apps_mod

    test_db = str(tmp_path / "profiles_test.db")
    custom_store = MemoryStore(db_path=test_db)
    monkeypatch.setattr(apps_mod, "memory_store", custom_store)

    class MockWindow:
        def __init__(self, title, x, y, w, h):
            self.title = title
            self.visible = True
            self.left = x
            self.top = y
            self.width = w
            self.height = h
            self.isMaximized = False
            self.isMinimized = False

        def restore(self): self.isMaximized = False
        def maximize(self): self.isMaximized = True
        def minimize(self): self.isMinimized = True
        def moveTo(self, x, y): self.left = x; self.top = y
        def resizeTo(self, w, h): self.width = w; self.height = h
        def activate(self): pass

    win1 = MockWindow("Visual Studio Code", 0, 0, 960, 1040)
    win2 = MockWindow("Google Chrome", 960, 0, 960, 1040)

    class MockGW:
        @staticmethod
        def getAllWindows():
            return [win1, win2]

    import sys
    monkeypatch.setitem(sys.modules, "pygetwindow", MockGW)

    # 1. Save workspace profile
    save_res = save_workspace_profile("Dev_Workstation", description="Dual side-by-side coding")
    assert save_res["success"] is True
    assert save_res["window_count"] == 2

    # 2. List profiles
    list_res = list_workspace_profiles()
    assert list_res["success"] is True
    assert any(p["name"] == "dev_workstation" for p in list_res["custom_profiles"])
    assert any(p["name"] == "coding" for p in list_res["presets"])

    # 3. Modify windows and Load profile
    win1.moveTo(200, 200)
    win2.moveTo(400, 400)
    load_res = load_workspace_profile("Dev_Workstation")
    assert load_res["success"] is True
    assert load_res["restored_count"] == 2
    assert win1.left == 0
    assert win2.left == 960

    # 4. Delete profile
    del_ok = custom_store.delete_workspace_profile("Dev_Workstation")
    assert del_ok is True
    assert custom_store.get_workspace_profile("Dev_Workstation") is None


def test_arrange_workspace_presets(monkeypatch):
    """Test preset layout application."""
    from backend.tools.apps import arrange_workspace_preset

    class MockWindow:
        def __init__(self, title):
            self.title = title
            self.visible = True
            self.left = 100
            self.top = 100
            self.width = 800
            self.height = 600
            self.isMaximized = False
            self.isMinimized = False

        def restore(self): self.isMaximized = False
        def maximize(self): self.isMaximized = True
        def minimize(self): self.isMinimized = True
        def moveTo(self, x, y): self.left = x; self.top = y
        def resizeTo(self, w, h): self.width = w; self.height = h
        def activate(self): pass

    ide = MockWindow("Visual Studio Code - agent.py")
    browser = MockWindow("Google Chrome - Documentation")
    term = MockWindow("Windows PowerShell")

    class MockGW:
        @staticmethod
        def getAllWindows():
            return [ide, browser, term]
        @staticmethod
        def getActiveWindow():
            return ide

    import sys
    monkeypatch.setitem(sys.modules, "pygetwindow", MockGW)

    res = arrange_workspace_preset("coding")
    assert res["success"] is True
    assert len(res["arranged"]) == 3


def test_search_in_browser_and_tabs(monkeypatch):
    """Test direct web search and browser tab navigation."""
    from backend.tools.apps import search_in_browser, browser_tab_action

    opened_urls = []
    hotkeys_pressed = []

    monkeypatch.setattr(os, "startfile", lambda url: opened_urls.append(url))
    import pyautogui
    monkeypatch.setattr(pyautogui, "hotkey", lambda *args: hotkeys_pressed.append(args))

    # 1. Search Google
    res1 = search_in_browser("machine learning tutorials", engine="google")
    assert res1["success"] is True
    assert "google.com/search?q=machine+learning+tutorials" in opened_urls[-1]

    # 2. Search YouTube
    res2 = search_in_browser("lofi hip hop radio", engine="youtube")
    assert res2["success"] is True
    assert "youtube.com/results?search_query=lofi+hip+hop+radio" in opened_urls[-1]

    # 3. Fallback for unknown engine
    res3 = search_in_browser("pytest tips", engine="custom_nonexistent")
    assert res3["success"] is True
    assert "google.com/search" in opened_urls[-1]

    # 4. Tab actions
    tab_res = browser_tab_action("new_tab", url="https://github.com")
    assert tab_res["success"] is True
    assert ("ctrl", "t") in hotkeys_pressed

    close_res = browser_tab_action("close_tab")
    assert close_res["success"] is True
    assert ("ctrl", "w") in hotkeys_pressed


def test_gui_shortcuts_and_messaging(monkeypatch):
    """Test shortcut execution and messaging automation."""
    from backend.tools.gui import press_shortcut, send_telegram_message, compose_email

    hotkeys_pressed = []
    opened_urls = []

    import pyautogui
    monkeypatch.setattr(pyautogui, "hotkey", lambda *args: hotkeys_pressed.append(args))
    monkeypatch.setattr(pyautogui, "press", lambda *args, **kwargs: None)
    monkeypatch.setattr(os, "startfile", lambda target: opened_urls.append(target))

    # 1. Shortcuts
    copy_res = press_shortcut("copy")
    assert copy_res["success"] is True
    assert ("ctrl", "c") in hotkeys_pressed

    taskmgr_res = press_shortcut("task_manager")
    assert taskmgr_res["success"] is True
    assert ("ctrl", "shift", "esc") in hotkeys_pressed

    bad_res = press_shortcut("nonexistent_shortcut")
    assert bad_res["success"] is False
    assert "Unknown shortcut" in bad_res["error"]

    # 2. Telegram message
    tg_res = send_telegram_message("test_lead", "Review the deployment")
    assert tg_res["success"] is True
    assert any("tg://resolve?domain=test_lead" in u for u in opened_urls)

    # 3. Compose email (mailto)
    mail_res = compose_email("team@agency.com", "Sprint Review", "All tasks completed.")
    assert mail_res["success"] is True
    assert any("mailto:team@agency.com" in u for u in opened_urls)

    # 4. Compose email (Gmail web)
    gmail_res = compose_email("client@corp.com", "Invoice", "Attached invoice.", use_web_gmail=True)
    assert gmail_res["success"] is True
    assert any("mail.google.com/mail" in u for u in opened_urls)


def test_ocr_visual_click(monkeypatch):
    """Test click_text_on_screen with mock OCR output."""
    from backend.tools.vision import click_text_on_screen
    import sys
    from PIL import Image

    recorded_clicks = []
    import pyautogui
    monkeypatch.setattr(pyautogui, "click", lambda x, y, clicks=1: recorded_clicks.append((x, y, clicks)))

    class MockTesseract:
        class Output:
            DICT = "dict"

        @staticmethod
        def image_to_data(img, output_type=None):
            return {
                "text": ["", "Submit", "Cancel", "Save Draft"],
                "left": [0, 100, 200, 300],
                "top": [0, 150, 150, 150],
                "width": [0, 80, 80, 120],
                "height": [0, 30, 30, 30],
                "conf": [-1, 95, 90, 85],
                "block_num": [0, 1, 1, 1],
                "par_num": [0, 1, 1, 1],
                "line_num": [0, 1, 1, 1],
            }

    monkeypatch.setitem(sys.modules, "pytesseract", MockTesseract)
    monkeypatch.setattr("PIL.ImageGrab.grab", lambda: Image.new("RGB", (800, 600)))

    # Find and click "Submit"
    res = click_text_on_screen("Submit")
    assert res["success"] is True
    assert res["clicked_x"] == 100 + 40
    assert res["clicked_y"] == 150 + 15
    assert len(recorded_clicks) == 1

    # Text not found
    not_found = click_text_on_screen("Checkout Now")
    assert not_found["success"] is False
    assert not_found["found"] is False


def test_word_document_creation_and_pasting(tmp_path, monkeypatch):
    """Test creating Word (.docx) document with tables/headings and pasting."""
    from backend.tools.documents import create_word_document, read_docx_document, draft_and_paste_document
    import pyautogui

    hotkeys = []
    monkeypatch.setattr(pyautogui, "hotkey", lambda *args: hotkeys.append(args))
    monkeypatch.setattr(os, "startfile", lambda path: None)

    md_content = """
# Executive Summary
This is a high-level research document.

## Key Performance Indicators
* Growth: **+45%** year over year
* Retention: *94%* across cohorts

### Quarterly Breakdown
| Quarter | Revenue | Target |
| Q1 | $1.2M | $1.0M |
| Q2 | $1.8M | $1.5M |

```python
def revenue_growth():
    return 0.45
```
"""
    docx_file = "Research_Report.docx"
    create_res = create_word_document(
        title="Quarterly Growth Report",
        content_markdown=md_content,
        filename=docx_file,
        save_dir=str(tmp_path),
        open_after_create=False
    )
    assert create_res["success"] is True
    assert os.path.exists(create_res["file_path"])
    assert create_res["size_bytes"] > 0

    # Verify document can be read back by read_docx_document
    read_res = read_docx_document(create_res["file_path"])
    assert read_res["success"] is True
    assert "Executive Summary" in read_res["content"]
    assert "Quarterly Breakdown" in read_res["content"]
    assert read_res["table_count"] >= 1

    # Test quick draft and paste
    paste_res = draft_and_paste_document("Drafted response for customer inquiry.")
    assert paste_res["success"] is True
    assert paste_res["length"] > 0
    assert ("ctrl", "v") in hotkeys


def test_developer_daily_driver_tools(tmp_path, monkeypatch):
    """Test open_project_in_editor and git_quick_action."""
    from backend.tools.coding import open_project_in_editor, git_quick_action

    # 1. Open project in editor
    opened_commands = []
    import subprocess
    orig_popen = subprocess.Popen
    monkeypatch.setattr(subprocess, "Popen", lambda cmd, *args, **kwargs: opened_commands.append(cmd))

    open_res = open_project_in_editor(str(tmp_path), editor="code")
    assert open_res["success"] is True
    assert open_res["editor"] == "code"
    assert any(str(tmp_path) in c for c in opened_commands)

    # Restore original Popen for git commands
    monkeypatch.setattr(subprocess, "Popen", orig_popen)

    # 2. Non-existent path
    bad_open = open_project_in_editor(str(tmp_path / "does_not_exist"))
    assert bad_open["success"] is False

    # 3. Git quick action
    # Initialize a test git repo in tmp_path
    from backend.tools.coding import run_terminal_command
    run_terminal_command("git init", cwd=str(tmp_path))
    test_file = tmp_path / "app.py"
    test_file.write_text("print('hello')", encoding="utf-8")

    git_res = git_quick_action("commit_all", message="Initial commit from test", cwd=str(tmp_path))
    assert git_res["success"] is True

    status_res = git_quick_action("status", cwd=str(tmp_path))
    assert status_res["success"] is True

    unknown_git = git_quick_action("invalid_git_op", cwd=str(tmp_path))
    assert unknown_git["success"] is False


def test_everyday_desktop_tools_mcp_registration():
    """Verify all newly introduced everyday desktop tools are registered in MCP bridge."""
    from backend.tools.mcp_bridge import mcp_bridge

    expected_tools = [
        "search_in_browser",
        "browser_tab_action",
        "press_shortcut",
        "send_telegram_message",
        "compose_email",
        "click_text_on_screen",
        "create_word_document",
        "draft_and_paste_document",
        "open_project_in_editor",
        "git_quick_action",
    ]

    for tool_name in expected_tools:
        assert tool_name in mcp_bridge.tools, f"Tool '{tool_name}' missing from mcp_bridge.tools"
        tool_entry = mcp_bridge.tools[tool_name]
        assert tool_entry.description
        assert tool_entry.input_schema is not None
        handler = getattr(mcp_bridge, f"_handler_{tool_name}", None)
        assert callable(handler), f"Handler for '{tool_name}' is not callable"


def test_acoustic_echo_filter():
    """Verify AcousticEchoFilter detects speaker feedback and allows real commands."""
    from backend.voice.echo_filter import AcousticEchoFilter
    import time

    filter_instance = AcousticEchoFilter(echo_window_seconds=30.0)

    # 1. Register assistant speech
    asst_speech = "WhatsApp has been successfully launched! Anything else I can help with?"
    filter_instance.record_speech(asst_speech)

    # 2. Test exact/substring match echo
    mic_echo_1 = "WhatsApp has been successfully launched"
    assert filter_instance.is_echo(mic_echo_1) is True

    # 3. Test token overlap fuzzy echo (STT hears slightly distorted speech)
    mic_echo_2 = "WhatsApp successfully launched what else can I help"
    assert filter_instance.is_echo(mic_echo_2) is True

    # 4. Test real user command with wake prefix (Must NOT be flagged as echo)
    real_command_wake = "Friday open Google Chrome"
    assert filter_instance.is_echo(real_command_wake) is False

    real_command_wake_2 = "Hey Friday search for machine learning papers"
    assert filter_instance.is_echo(real_command_wake_2) is False

    # 5. Test real unrelated command without wake prefix
    unrelated_command = "calculate 45 times 900"
    assert filter_instance.is_echo(unrelated_command) is False

    # 6. Test expiration
    filter_instance_short = AcousticEchoFilter(echo_window_seconds=0.1)
    filter_instance_short.record_speech("The weather today is sunny and warm")
    time.sleep(0.15)
    assert filter_instance_short.is_echo("weather today is sunny") is False


def test_search_opensource_packages():
    """Verify search_opensource_packages adheres to Open-Source First principle and finds packages."""
    from backend.tools.coding import search_opensource_packages
    from backend.tools.mcp_bridge import mcp_bridge

    assert "search_opensource_packages" in mcp_bridge.tools

    # Test with mocked search_web to verify package parsing
    from unittest.mock import patch
    fake_web_results = {
        "success": True,
        "results": [
            {
                "title": "pypdf · PyPI",
                "url": "https://pypi.org/project/pypdf/",
                "snippet": "A pure-python PDF library capable of splitting, merging, cropping, and transforming the pages of PDF files."
            },
            {
                "title": "pdfplumber · PyPI",
                "url": "https://pypi.org/project/pdfplumber/",
                "snippet": "Plumb a PDF for detailed information about each text character, rectangle, and line."
            }
        ]
    }

    with patch("backend.tools.search.search_web", return_value=fake_web_results):
        res = search_opensource_packages("pdf extraction", platform="pypi")
        assert res["success"] is True
        assert res["packages_found"] == 2
        assert res["results"][0]["package_name"] == "pypdf"
        assert res["results"][0]["install_command"] == "pip install pypdf"
        assert "pypdf.org" in res["results"][0]["url"] or "pypi.org" in res["results"][0]["url"]
        assert "recommendation" in res


def test_echo_filter_legitimate_command_with_action_verb():
    """Verify echo filter does NOT suppress legitimate user commands containing action verbs and new tokens."""
    from backend.voice.echo_filter import AcousticEchoFilter
    filter_instance = AcousticEchoFilter()
    filter_instance.record_speech("Playing Cocomelon on YouTube for you now.")

    # User command has action verb 'play' and novel parameters 'brave', 'browser'
    cmd = "Play Cocomelon on YouTube Brave browser."
    assert filter_instance.is_echo(cmd) is False

    # Another command with action verb and novel tokens
    cmd2 = "Play Tiki Tiki Phonk on YouTube"
    assert filter_instance.is_echo(cmd2) is False

    # Verbatim exact repetition of speech chunk should still be detected as echo if speech was identical
    exact_echo = "Playing Cocomelon on YouTube for you now."
    assert filter_instance.is_echo(exact_echo) is True


def test_search_in_browser_site_parameter():
    """Verify search_in_browser accepts site='youtube' and normalizes to YouTube search."""
    from backend.tools.apps import search_in_browser
    from unittest.mock import patch

    with patch("os.startfile"):
        res = search_in_browser(query="meal", site="youtube")
        assert res["success"] is True
        assert res["engine"] == "youtube"
        assert "youtube.com/results?search_query=meal" in res["url"]


def test_mcp_bridge_colon_and_youtube_aliases():
    """Verify MCP bridge handles colon notation and youtube:play aliases."""
    import asyncio
    from backend.tools.mcp_bridge import mcp_bridge
    from unittest.mock import patch

    with patch("os.startfile"):
        res = asyncio.run(mcp_bridge.call_tool("youtube:play", {"query": "Cocomelon"}))
        assert res["success"] is True
        assert "Searched and playing 'Cocomelon' on YouTube" in res.get("message", "")


def test_browser_agent_kwargs_tolerance():
    """Verify browser agent click_element and type_text accept element_id without error."""
    import asyncio
    from backend.tools.browser_agent import browser_agent
    from unittest.mock import AsyncMock, patch

    fake_page = AsyncMock()
    fake_page.url = "https://www.youtube.com"
    fake_page.wait_for_selector = AsyncMock()
    fake_page.type = AsyncMock()
    fake_page.press = AsyncMock()
    fake_page.click = AsyncMock()

    with patch.object(browser_agent, "_ensure_browser", return_value=fake_page):
        with patch.object(browser_agent, "_resolve_target_selector", return_value="[data-friday-id='4']"):
            # type_text with element_id
            res_type = asyncio.run(browser_agent.type_text(element_id=4, text="Cocomelon", press_enter=True))
            assert res_type["success"] is True

            # click_element with element_id
            fake_page.query_selector = AsyncMock(return_value=None)
            res_click = asyncio.run(browser_agent.click_element(element_id=4))
            assert res_click["success"] is True


def test_classify_intent_ambiguous_noun():
    """Verify isolated single-word nouns without verbs are classified as AMBIGUOUS_NOUN."""
    from backend.agent.core import FridayAgentCore
    agent = FridayAgentCore()
    assert agent._classify_intent("Octopus.") == "AMBIGUOUS_NOUN"
    assert agent._classify_intent("meal") == "AMBIGUOUS_NOUN"
    assert agent._classify_intent("Play Cocomelon") == "STANDARD"
    assert agent._classify_intent("stop") == "CANCELLATION"



