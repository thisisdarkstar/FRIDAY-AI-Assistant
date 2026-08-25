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


# --- HTML Index Route ---

@app.get("/", response_class=HTMLResponse)
async def get_dashboard():
    try:
        template = jinja_env.get_template("index.html")
        rendered = template.render(write_token=_WRITE_TOKEN)
        return HTMLResponse(content=rendered)
    except Exception as e:
        logger.error(f"Error rendering index.html template: {e}", exc_info=True)
        return HTMLResponse(f"<h1>FRIDAY AI Server</h1><p>Error rendering UI: {e}</p>")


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
async def health_check():
    return {
        "status": "healthy",
        "timestamp": time.time(),
        "memory_items": len(memory_store.get_all_preferences()),
        "registered_mcp_tools": len(mcp_bridge.tools)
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
    elif action == "lock":
        import subprocess
        subprocess.run(["rundll32.exe", "user32.dll,LockWorkStation"])
        res = {"success": True, "message": "Workstation locked"}
    elif action in {"mute", "unmute"}:
        res = await mcp_bridge.call_tool("change_volume", {"delta": 0})
    else:
        res = {"success": True, "message": f"Action '{action}' dispatched"}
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
    return {
        "llm_endpoint": os.getenv("LLM_ENDPOINT", "http://localhost:11434/v1"),
        "llm_model": os.getenv("LLM_MODEL", "qwen2.5:1.5b"),
        "groq_model": os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
        "has_groq_key": bool(os.getenv("GROQ_API_KEY") and os.getenv("GROQ_API_KEY") != "your_groq_api_key_here"),
        "tts_voice": "aria",
        "has_api_key": False
    }


@app.post("/api/settings")
async def save_settings(req: Request):
    data = await req.json()
    logger.info(f"Updated settings: {data}")
    return {"success": True, "message": "Settings saved"}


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
            {"id": "qwen2.5:1.5b", "name": "Qwen 2.5 1.5B (Ollama)"},
            {"id": "qwen2.5:7b", "name": "Qwen 2.5 7B (Ollama)"},
            {"id": "openai/gpt-oss-120b", "name": "GPT-OSS 120B (Groq)"},
            {"id": "llama-3.3-70b-versatile", "name": "Llama 3.3 70B (Groq)"},
            {"id": "qwen-2.5-coder-32b", "name": "Qwen 2.5 Coder 32B (Groq)"},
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
