"""
FRIDAY Async Core Server - FastAPI
High-performance async server supporting Jinja2 template rendering, WebSockets, REST APIs, MCP Tools, and real-time audio streams.
"""

import os
import time
import logging
from typing import Any, Dict, Optional, List
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import jinja2

from backend.server.websocket_manager import ws_manager
from backend.memory.store import memory_store
from backend.tools.mcp_bridge import mcp_bridge
from backend.tools.registry import default_registry

logger = logging.getLogger(__name__)

# Initialize FastAPI App
app = FastAPI(
    title="FRIDAY AI - Async Core Server",
    description="Next-Gen Personal AI Assistant Core",
    version="2.0.0"
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Paths
base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
static_dir = os.path.join(base_dir, "frontend", "static")
templates_dir = os.path.join(base_dir, "frontend", "templates")
screenshots_dir = os.path.join(base_dir, "data", "screenshots")
os.makedirs(screenshots_dir, exist_ok=True)

# Mount Static Files
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

# Mount React Desktop HUD Assets
hud_dist_dir = os.path.join(base_dir, "apps", "desktop-ui", "dist")
hud_assets_dir = os.path.join(hud_dist_dir, "assets")
if os.path.exists(hud_assets_dir):
    app.mount("/assets", StaticFiles(directory=hud_assets_dir), name="assets")

# Configure Jinja2 Environment
jinja_env = jinja2.Environment(
    loader=jinja2.FileSystemLoader(templates_dir),
    autoescape=jinja2.select_autoescape(['html', 'xml'])
)

def template_url_for(endpoint: str, **kwargs) -> str:
    """Helper to resolve static URLs formatted like Flask's url_for('static', filename='...')."""
    if endpoint == "static":
        filename = kwargs.get("filename") or kwargs.get("path", "")
        return f"/static/{filename}"
    return f"/{endpoint}"

jinja_env.globals["url_for"] = template_url_for
_WRITE_TOKEN = "friday_authenticated_session_token"


# --- Request Schemas ---

class CommandRequest(BaseModel):
    command: Optional[str] = None
    query: Optional[str] = None
    source: Optional[str] = "web"
    stream: Optional[bool] = True


class VolumeRequest(BaseModel):
    action: Optional[str] = None
    level: Optional[int] = None


class BrightnessRequest(BaseModel):
    action: Optional[str] = None
    level: Optional[int] = None


class TTSRequest(BaseModel):
    text: Optional[str] = None
    message: Optional[str] = None
    voice: Optional[str] = None


# --- HTML UI Routes ---

@app.get("/", response_class=HTMLResponse)
@app.get("/hud", response_class=HTMLResponse)
async def get_desktop_hud():
    """Serve the modern React Desktop HUD with Orb Visualizer."""
    hud_index = os.path.join(hud_dist_dir, "index.html")
    if os.path.exists(hud_index):
        with open(hud_index, "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    # Fallback to classic dashboard if HUD dist is not built
    return await get_classic_dashboard()


@app.get("/classic", response_class=HTMLResponse)
async def get_classic_dashboard():
    """Serve the classic workbench dashboard."""
    try:
        template = jinja_env.get_template("index.html")
        rendered = template.render(write_token=_WRITE_TOKEN)
        return HTMLResponse(content=rendered)
    except Exception as e:
        logger.error(f"Error rendering index.html template: {e}", exc_info=True)
        return HTMLResponse(f"<h1>FRIDAY AI Server</h1><p>Error rendering UI: {e}</p>")


# --- TTS Endpoints ---

@app.post("/api/tts")
async def handle_tts(req: Request):
    """Synthesize and stream audio response."""
    body = {}
    try:
        body = await req.json()
    except Exception:
        pass
    text = body.get("text") or body.get("message") or ""
    if not text:
        return {"success": False, "error": "No text provided for speech synthesis"}

    from backend.voice.engine import voice_engine
    voice_engine.speak(text)
    return {"success": True, "message": "Speech synthesis completed"}


@app.post("/api/tts/stop")
@app.post("/api/tts/barge-in")
async def handle_tts_stop():
    """Stop active speech synthesis immediately (Barge-In)."""
    from backend.voice.engine import voice_engine
    voice_engine.stop_tts()
    return {"success": True, "message": "TTS audio playback interrupted"}


@app.get("/api/tts/status")
async def get_tts_status():
    """Get active TTS status."""
    from backend.voice.engine import voice_engine
    return {
        "success": True,
        "playing": voice_engine.is_speaking,
        "queued": 0,
        "current_voice_id": "en-US-AriaNeural"
    }


# --- Voice STT & Processing Endpoints ---

@app.post("/api/voice/process")
async def process_voice_input(req: Request):
    """Process voice transcription from UI and speak assistant response."""
    body = {}
    try:
        body = await req.json()
    except Exception:
        pass

    text = body.get("text") or body.get("query") or body.get("command") or ""
    if not text.strip():
        return {"success": False, "error": "Empty voice text"}

    logger.info(f"Processing Voice Command: '{text}'")
    from backend.agent.core import friday_agent
    from backend.voice.engine import voice_engine

    memory_store.log_interaction(role="user", content=text)
    await ws_manager.broadcast("command_received", {"command": text, "source": "voice"})

    # Run agent step
    result = await friday_agent.run_step(text)
    response_text = result.get("response", "Command processed.")

    memory_store.log_interaction(role="assistant", content=response_text)
    await ws_manager.broadcast("response", {"text": response_text, "status": "completed"})

    # Speak response via TTS asynchronously
    if body.get("speak", True):
        try:
            await ws_manager.broadcast("tts_start", {"text": response_text})
            voice_engine.speak(response_text)
            # Estimate speech duration and broadcast tts_end
            words_count = len(response_text.split())
            est_duration = max(1.5, words_count * 0.35)
            asyncio.create_task(_broadcast_tts_end(est_duration))
        except Exception as e:
            logger.error(f"Voice speech error: {e}")

    return {
        "success": True,
        "text": text,
        "response": response_text,
        "display": response_text,
        "speech": response_text,
        "status": "completed",
        "tools_called": result.get("tools_called", [])
    }


async def _broadcast_tts_end(delay: float):
    await asyncio.sleep(delay)
    await ws_manager.broadcast("tts_end", {})


# --- Model Management Endpoints ---

@app.get("/api/models")
async def get_available_models():
    """Get active model and list of discovered/supported models."""
    from backend.agent.core import friday_agent
    import httpx
    
    current_info = friday_agent.get_model_info()
    available = [
        {"provider": "ollama", "name": "qwen2.5:1.5b", "description": "Ultra-fast local model (default)"},
        {"provider": "ollama", "name": "qwen2.5:7b", "description": "High capability local model"},
        {"provider": "ollama", "name": "llama3.2:3b", "description": "Lightweight meta model"},
        {"provider": "ollama", "name": "hermes3:8b", "description": "Hermes 3 agentic function caller"},
        {"provider": "groq", "name": "llama-3.3-70b-versatile", "description": "Groq Cloud ultra-fast 70B (<200ms)"},
        {"provider": "groq", "name": "openai/gpt-oss-120b", "description": "Groq OSS 120B reasoning model"},
        {"provider": "groq", "name": "deepseek-r1-distill-llama-70b", "description": "Groq DeepSeek R1 reasoning"},
    ]

    # Dynamically check local Ollama models
    try:
        async with httpx.AsyncClient(timeout=2.0) as client:
            resp = await client.get("http://localhost:11434/api/tags")
            if resp.status_code == 200:
                tags_data = resp.json()
                for m in tags_data.get("models", []):
                    m_name = m.get("name")
                    if m_name and not any(x["name"] == m_name for x in available):
                        available.insert(0, {"provider": "ollama", "name": m_name, "description": "Installed Local Ollama Model"})
    except Exception:
        pass

    return {
        "success": True,
        "current": current_info,
        "available_models": available
    }


@app.post("/api/models/switch")
async def switch_model(req: Request):
    """Dynamically switch active LLM provider and model."""
    body = {}
    try:
        body = await req.json()
    except Exception:
        pass

    provider = body.get("provider", "ollama")
    model_name = body.get("model") or body.get("model_name")
    api_key = body.get("api_key")
    api_base = body.get("api_base")

    if not model_name:
        return {"success": False, "error": "model name is required"}

    from backend.agent.core import friday_agent
    try:
        info = friday_agent.configure_model(
            provider=provider,
            model_name=model_name,
            api_key=api_key,
            api_base=api_base
        )
        await ws_manager.broadcast("model_switched", info)
        return {"success": True, "message": f"Successfully switched to {model_name}", "model_info": info}
    except Exception as e:
        return {"success": False, "error": str(e)}


@app.post("/api/voice/normalize")
async def normalize_voice_text(req: Request):
    """Normalize text transcriptions for display or speech."""
    body = {}
    try:
        body = await req.json()
    except Exception:
        pass
    raw = body.get("text", "")
    # Simple clean up
    normalized = raw.strip()
    return {"success": True, "raw_text": raw, "normalized_text": normalized}


# --- WebSocket Endpoint ---

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await ws_manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_json()
            event_type = data.get("type", "unknown")
            payload = data.get("data", {})

            if event_type == "ping":
                await ws_manager.send_to(websocket, "pong", {"timestamp": time.time()})
            elif event_type == "command":
                cmd = payload.get("command", "")
                logger.info(f"Received WS command: {cmd}")
                await ws_manager.broadcast("status", {"state": "thinking", "query": cmd})
                
                from backend.agent.core import friday_agent
                result = await friday_agent.run_step(cmd)
                response_text = result.get("response", "Done.")
                
                await ws_manager.broadcast("response", {
                    "text": response_text,
                    "status": "completed"
                })
    except WebSocketDisconnect:
        await ws_manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        await ws_manager.disconnect(websocket)


# --- REST API Endpoints ---

@app.get("/api/health")
@app.get("/health")
async def health_check():
    import shutil
    import sys
    from backend.tools.health import run_system_health_check
    diag = run_system_health_check()
    
    llm_provider = os.getenv("LLM_PROVIDER", "ollama")
    groq_key = os.getenv("GROQ_API_KEY", "").strip()
    llm_reachable = True
    if llm_provider == "groq" and (not groq_key or groq_key == "your_groq_api_key_here"):
        llm_reachable = False
        
    tess_path = shutil.which("tesseract") or (r"C:\Program Files\Tesseract-OCR\tesseract.exe" if os.path.exists(r"C:\Program Files\Tesseract-OCR\tesseract.exe") else None)

    return {
        "success": True,
        "status": "healthy",
        "timestamp": time.time(),
        "llm": {
            "reachable": llm_reachable,
            "provider": llm_provider,
            "model": os.getenv("LLM_MODEL", "qwen2.5:14b-instruct" if llm_provider == "ollama" else "llama-3.3-70b-versatile"),
            "endpoint": os.getenv("LLM_ENDPOINT", "http://localhost:11434/v1" if llm_provider == "ollama" else "https://api.groq.com/openai/v1"),
            "error": None if llm_reachable else "Groq API key not configured"
        },
        "tts": {
            "available": True,
            "voices": [{"id": "en-US-AriaNeural", "name": "Microsoft Aria (Neural)"}],
            "runtime": {
                "playing": False,
                "queued": 0,
                "current_voice_id": "en-US-AriaNeural"
            }
        },
        "tesseract": {
            "available": tess_path is not None,
            "detected_path": tess_path
        },
        "audio_ducking": {
            "available": True,
            "method": "pycaw (Windows Core Audio)"
        },
        "voice_state": "ready",
        "tools": {
            "total": len(mcp_bridge.tools),
            "schema_coverage": 1.0,
            "confirmation_required": ["execute_terminal_command"],
            "missing_schemas": []
        },
        "reminders": {
            "pending_count": 0,
            "fired_count": 0,
            "next_due": None
        },
        "runtime": {
            "python": sys.version.split()[0],
            "env_exists": os.path.exists(".env"),
            "cwd": os.getcwd()
        },
        "diagnostics": diag.get("diagnostics", {})
    }


@app.get("/api/system")
async def get_system_status():
    import psutil
    cpu_percent = psutil.cpu_percent(interval=None)
    mem = psutil.virtual_memory()
    return {
        "success": True,
        "cpu_percent": cpu_percent,
        "memory_percent": mem.percent,
        "battery_percent": getattr(psutil.sensors_battery(), "percent", 100) if hasattr(psutil, "sensors_battery") and psutil.sensors_battery() else 100,
        "system": {
            "cpu_percent": cpu_percent,
            "memory_percent": mem.percent,
            "volume": 70,
            "brightness": 80
        }
    }


@app.post("/api/command")
async def execute_command(req: CommandRequest):
    cmd = req.command or req.query or ""
    if not cmd.strip():
        return {"success": False, "error": "Empty command"}

    logger.info(f"Executing API command: {cmd}")
    from backend.agent.core import friday_agent
    
    memory_store.log_interaction(role="user", content=cmd)
    await ws_manager.broadcast("command_received", {"command": cmd})
    
    # Run agent loop
    result = await friday_agent.run_step(cmd)
    response_text = result.get("response", "Action completed.")
    
    memory_store.log_interaction(role="assistant", content=response_text)
    await ws_manager.broadcast("response", {"text": response_text, "status": "completed"})

    return {
        "success": result.get("success", True),
        "query": cmd,
        "response": response_text,
        "text": response_text,
        "display": response_text,
        "speech": response_text,
        "status": "completed",
        "tools_called": result.get("tools_called", [])
    }


@app.post("/api/action/{action}")
async def handle_quick_action(action: str):
    logger.info(f"Quick action requested: {action}")
    if action == "screenshot":
        res = await mcp_bridge.call_tool("take_screenshot", {})
    elif action == "lock" or action == "sleep":
        import subprocess
        subprocess.run(["rundll32.exe", "user32.dll,LockWorkStation"])
        res = {"success": True, "message": "Workstation locked"}
    elif action == "volume_up":
        res = await mcp_bridge.call_tool("change_volume", {"delta": 10})
    elif action == "volume_down":
        res = await mcp_bridge.call_tool("change_volume", {"delta": -10})
    elif action == "brightness_up":
        res = await mcp_bridge.call_tool("change_brightness", {"delta": 10})
    elif action == "brightness_down":
        res = await mcp_bridge.call_tool("change_brightness", {"delta": -10})
    elif action in {"mute", "unmute"}:
        res = await mcp_bridge.call_tool("change_volume", {"delta": 0})
    elif action == "copy" or action == "clipboard" or action == "test_clipboard":
        res = await mcp_bridge.call_tool("read_clipboard", {})
    elif action == "test_weather":
        res = await mcp_bridge.call_tool("get_weather", {"location": "London"})
    elif action == "test_search":
        res = await mcp_bridge.call_tool("search_web", {"query": "latest open source AI models"})
    elif action == "test_timer":
        res = await mcp_bridge.call_tool("set_timer", {"seconds": 60, "message": "Quick 1-Minute Timer Test"})
    else:
        res = {"success": True, "message": f"Action '{action}' dispatched"}
    
    # Format response text for UI
    msg = res.get("message") or res.get("weather") or res.get("text") or str(res)
    res["response"] = msg
    return res


@app.get("/api/volume")
@app.post("/api/volume")
async def handle_volume(req: Optional[VolumeRequest] = None):
    if req and req.level is not None:
        return await mcp_bridge.call_tool("set_volume", {"level": req.level})
    elif req and req.action == "up":
        return await mcp_bridge.call_tool("change_volume", {"delta": 10})
    elif req and req.action == "down":
        return await mcp_bridge.call_tool("change_volume", {"delta": -10})
    return {"success": True, "level": 70}


@app.get("/api/brightness")
@app.post("/api/brightness")
async def handle_brightness(req: Optional[BrightnessRequest] = None):
    if req and req.level is not None:
        return await mcp_bridge.call_tool("set_brightness", {"level": req.level})
    return {"success": True, "level": 80}


@app.get("/api/reminders")
async def get_reminders():
    from backend.tools.scheduler import assistant_scheduler
    return {"success": True, "reminders": assistant_scheduler.list_reminders()}


@app.post("/api/reminders/{reminder_id}/cancel")
async def cancel_reminder(reminder_id: str):
    from backend.tools.scheduler import assistant_scheduler
    return assistant_scheduler.cancel_reminder(reminder_id)


@app.get("/api/screenshots")
async def get_screenshots():
    shots = []
    if os.path.exists(screenshots_dir):
        files = sorted(os.listdir(screenshots_dir), reverse=True)
        for idx, fname in enumerate(files):
            if fname.endswith((".png", ".jpg")):
                shots.append({
                    "index": idx,
                    "filename": fname,
                    "path": os.path.join(screenshots_dir, fname),
                    "timestamp": os.path.getmtime(os.path.join(screenshots_dir, fname))
                })
    return {"success": True, "screenshots": shots}


@app.get("/api/screenshots/{index}/thumbnail")
async def get_screenshot_thumbnail(index: int):
    shots = (await get_screenshots())["screenshots"]
    if 0 <= index < len(shots):
        return FileResponse(shots[index]["path"])
    raise HTTPException(status_code=404, detail="Screenshot not found")


@app.post("/api/screenshots/{index}/open")
async def open_screenshot(index: int):
    shots = (await get_screenshots())["screenshots"]
    if 0 <= index < len(shots):
        os.startfile(shots[index]["path"])
        return {"success": True, "message": "Screenshot opened"}
    raise HTTPException(status_code=404, detail="Screenshot not found")


@app.post("/api/screenshots/{index}/delete")
async def delete_screenshot(index: int):
    shots = (await get_screenshots())["screenshots"]
    if 0 <= index < len(shots):
        os.remove(shots[index]["path"])
        return {"success": True, "message": "Screenshot deleted"}
    raise HTTPException(status_code=404, detail="Screenshot not found")


@app.post("/api/screenshots/delete_all")
async def delete_all_screenshots():
    shots = (await get_screenshots())["screenshots"]
    for s in shots:
        try:
            os.remove(s["path"])
        except Exception:
            pass
    return {"success": True, "message": "All screenshots deleted"}


@app.get("/api/voices")
async def list_voices():
    return {
        "success": True,
        "voices": [
            {"id": "aria", "name": "Aria (Neural Female)", "provider": "edge"},
            {"id": "guy", "name": "Guy (Neural Male)", "provider": "edge"},
            {"id": "jenny", "name": "Jenny (Neural Female)", "provider": "edge"},
        ]
    }


@app.get("/api/tts/status")
async def get_tts_status():
    from backend.voice.engine import voice_engine
    return {"playing": voice_engine.is_speaking, "barge_in_active": False}


@app.post("/api/tts/stop")
async def stop_tts():
    from backend.voice.engine import voice_engine
    voice_engine.stop_tts()
    return {"success": True, "message": "TTS stopped"}


@app.get("/api/voice/status")
async def get_voice_status():
    return {"listening": True, "transcription": "", "response": ""}


@app.post("/api/client-log")
async def receive_client_log(req: Request):
    try:
        body = await req.json()
        logger.debug(f"[ClientLog] {body}")
    except Exception:
        pass
    return {"success": True}


@app.get("/api/settings")
async def get_settings():
    from backend.agent.core import friday_agent
    groq_key = os.getenv("GROQ_API_KEY", "")
    has_key = bool(groq_key and groq_key != "your_groq_api_key_here")
    preview = f"{groq_key[:6]}...{groq_key[-4:]}" if has_key and len(groq_key) > 10 else ("Configured" if has_key else "")
    
    return {
        "llm_provider": os.getenv("LLM_PROVIDER", friday_agent.provider),
        "llm_endpoint": os.getenv("LLM_ENDPOINT", getattr(friday_agent, "api_base", "http://localhost:11434/v1")),
        "llm_model": os.getenv("LLM_MODEL", friday_agent.model_name),
        "groq_model": os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
        "groq_api_key_preview": preview,
        "has_groq_key": has_key,
        "tts_voice": "aria",
        "active_provider": friday_agent.provider,
        "active_model": friday_agent.model_name
    }


@app.post("/api/settings")
async def save_settings(req: Request):
    data = await req.json()
    logger.info(f"Saving settings: {data}")

    if "llm_provider" in data:
        os.environ["LLM_PROVIDER"] = data["llm_provider"]
    if "groq_api_key" in data and data["groq_api_key"].strip():
        os.environ["GROQ_API_KEY"] = data["groq_api_key"].strip()
    if "groq_model" in data and data["groq_model"]:
        os.environ["GROQ_MODEL"] = data["groq_model"]
    if "llm_endpoint" in data and data["llm_endpoint"]:
        os.environ["LLM_ENDPOINT"] = data["llm_endpoint"]
    if "llm_model" in data and data["llm_model"]:
        os.environ["LLM_MODEL"] = data["llm_model"]

    # Re-initialize agent with new runtime parameters
    from backend.agent.core import FridayAgentCore
    import backend.agent.core as agent_mod
    agent_mod.friday_agent = FridayAgentCore()

    return {
        "success": True,
        "message": f"Settings saved. Active: {agent_mod.friday_agent.provider.upper()} ({agent_mod.friday_agent.model_name})",
        "active_provider": agent_mod.friday_agent.provider,
        "active_model": agent_mod.friday_agent.model_name
    }


@app.post("/api/test-llm")
async def test_llm_connection():
    from backend.agent.core import friday_agent
    t0 = time.perf_counter()
    res = await friday_agent.run_step("Say 'LLM is online and ready!'")
    dur_ms = int((time.perf_counter() - t0) * 1000)
    
    if res.get("success"):
        return {
            "success": True,
            "latency_ms": dur_ms,
            "provider": friday_agent.provider,
            "model": friday_agent.model_name,
            "response": res.get("response", "")
        }
    return {
        "success": False,
        "error": res.get("error", "Unknown error"),
        "provider": friday_agent.provider,
        "latency_ms": dur_ms
    }


@app.get("/api/history")
async def get_command_history(limit: int = 50):
    """Return persistent command dialogue history from SQLite."""
    history = memory_store.get_recent_history(limit=limit)
    return {"success": True, "history": history}


@app.get("/api/artifacts")
async def get_artifacts():
    """Return generated artifacts and session items."""
    return {"success": True, "artifacts": []}


@app.get("/api/models")
async def get_available_models(url: Optional[str] = None):
    """List or proxy available models from Ollama, Groq, or local inference."""
    base_url = (url or os.getenv("LLM_ENDPOINT", "http://localhost:11434/v1")).rstrip("/")
    try:
        import httpx
        async with httpx.AsyncClient(timeout=4.0) as client:
            resp = await client.get(f"{base_url}/models")
            if resp.status_code == 200:
                return resp.json()
    except Exception as e:
        logger.debug(f"Models proxy fallback: {e}")

    return {
        "data": [
            {"id": "hermes3:latest", "name": "Hermes 3 Llama 3.1 8B (Ollama)"},
            {"id": "hermes3:70b", "name": "Hermes 3 Llama 3.1 70B (Ollama)"},
            {"id": "qwen2.5:1.5b", "name": "Qwen 2.5 1.5B (Ollama)"},
            {"id": "qwen2.5:7b", "name": "Qwen 2.5 7B (Ollama)"},
            {"id": "openai/gpt-oss-120b", "name": "GPT-OSS 120B (Groq)"},
            {"id": "llama-3.3-70b-versatile", "name": "Llama 3.3 70B (Groq)"},
            {"id": "qwen-2.5-coder-32b", "name": "Qwen 2.5 Coder 32B (Groq)"},
            {"id": "deepseek-r1-distill-llama-70b", "name": "DeepSeek R1 Distill 70B (Groq)"},
        ]
    }


@app.get("/api/briefing")
async def get_startup_briefing():
    """Startup greeting and system status message."""
    user_name = memory_store.get_preference("user_name", "Boss")
    return {"success": True, "text": f"Welcome, {user_name}. All systems online and ready."}


@app.get("/api/session/state")
async def get_session_state():
    """Return voice, interaction, and pending modal state."""
    from backend.voice.engine import voice_engine
    return {
        "success": True,
        "voice": {"listening": True, "transcription": "", "response": ""},
        "voice_state": "speaking" if voice_engine.is_speaking else "idle",
        "pending": None,
        "requires_reply": False,
        "choices": [],
        "assistant_state": {}
    }


@app.post("/api/session/clear-pending")
async def clear_pending_session():
    return {"success": True, "cleared": True}


@app.post("/api/screen/analyze")
async def handle_screen_analysis(req: Request):
    """Analyze current desktop screen using Vision LLM."""
    from backend.tools.vision import analyze_screen
    body = {}
    try:
        body = await req.json()
    except Exception:
        pass
    prompt = body.get("prompt", "Describe what is on the screen and identify any errors or key UI elements")
    return await analyze_screen(prompt=prompt)


@app.post("/api/code/refactor")
async def handle_code_refactor(req: Request):
    """Refactor or update a code file via Autonomous Coding Engine."""
    from backend.agent.coder import coding_engine
    body = await req.json()
    file_path = body.get("file_path", "")
    instruction = body.get("instruction", "")
    if not file_path or not instruction:
        return {"success": False, "error": "Both 'file_path' and 'instruction' are required"}
    return await coding_engine.refactor_file(file_path, instruction)


@app.post("/api/code/auto-debug")
async def handle_auto_debug(req: Request):
    """Run test suite and iteratively patch target code file until tests pass."""
    from backend.agent.coder import coding_engine
    body = await req.json()
    test_cmd = body.get("test_command", "pytest")
    target_file = body.get("target_file")
    max_attempts = body.get("max_attempts", 3)
    return await coding_engine.run_test_and_debug_loop(
        test_command=test_cmd,
        target_file=target_file,
        max_attempts=max_attempts
    )


@app.post("/api/hermes/create-skill")
async def handle_hermes_create_skill(req: Request):
    """Autonomously create, persist, and activate a new Hermes skill."""
    from backend.agent.hermes_agent import hermes_agent
    body = await req.json()
    skill_name = body.get("skill_name", "")
    code = body.get("python_code", "")
    desc = body.get("description", "")
    if not skill_name or not code:
        return {"success": False, "error": "Both 'skill_name' and 'python_code' are required"}
    return await hermes_agent.create_new_skill(skill_name, code, desc)


@app.get("/api/hermes/skills")
async def get_hermes_skills():
    """List all dynamically learned skills."""
    from backend.agent.hermes_agent import hermes_agent
    return hermes_agent.list_learned_skills()


@app.post("/api/hermes/goal")
async def handle_hermes_goal(req: Request):
    """Run Hermes multi-step autonomous goal planning and execution."""
    from backend.agent.hermes_agent import hermes_agent
    body = await req.json()
    goal = body.get("goal", "")
    max_steps = body.get("max_steps", 5)
    if not goal:
        return {"success": False, "error": "'goal' parameter is required"}
    return await hermes_agent.execute_autonomous_goal(goal=goal, max_steps=max_steps)
