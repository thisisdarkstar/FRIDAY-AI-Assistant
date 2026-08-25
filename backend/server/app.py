"""
FRIDAY Async Core Server - FastAPI
High-performance async server supporting WebSockets, REST APIs, MCP Tools, and real-time audio streams.
"""

import os
import time
import logging
from typing import Any, Dict, Optional
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from backend.server.websocket_manager import ws_manager
from backend.memory.store import memory_store
from backend.tools.mcp_bridge import mcp_bridge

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

# Mount Static Files
static_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "frontend", "static")
templates_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "frontend", "templates")

if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")


# --- Request Schemas ---

class CommandRequest(BaseModel):
    command: str
    source: Optional[str] = "web"
    stream: Optional[bool] = True


class VolumeRequest(BaseModel):
    action: Optional[str] = None
    level: Optional[int] = None


class BrightnessRequest(BaseModel):
    action: Optional[str] = None
    level: Optional[int] = None


class TTSRequest(BaseModel):
    text: str
    voice: Optional[str] = "aria"


# --- HTML Index Route ---

@app.get("/", response_class=HTMLResponse)
async def get_dashboard():
    index_file = os.path.join(templates_dir, "index.html")
    if os.path.exists(index_file):
        with open(index_file, "r", encoding="utf-8") as f:
            content = f.read()
            # Replace template tags if present
            content = content.replace("{{ write_token }}", "friday_authenticated_session")
            return HTMLResponse(content=content)
    return HTMLResponse("<h1>FRIDAY AI Server Online</h1>")


# --- WebSocket Endpoint ---

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await ws_manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_json()
            event_type = data.get("type", "unknown")
            payload = data.get("data", {})

            # Handle incoming WebSocket messages
            if event_type == "ping":
                await ws_manager.send_to(websocket, "pong", {"timestamp": time.time()})
            elif event_type == "command":
                cmd = payload.get("command", "")
                logger.info(f"Received WS command: {cmd}")
                # Broadcast processing state
                await ws_manager.broadcast("status", {"state": "thinking", "query": cmd})
                # Echo test response (or dispatch to agent)
                await ws_manager.broadcast("response", {
                    "text": f"Processed command: {cmd}",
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
    }


@app.post("/api/command")
async def execute_command(req: CommandRequest):
    logger.info(f"Executing API command: {req.command}")
    from backend.agent.core import friday_agent
    
    memory_store.log_interaction(role="user", content=req.command)
    await ws_manager.broadcast("command_received", {"command": req.command})
    
    # Run agent loop
    result = await friday_agent.run_step(req.command)
    response_text = result.get("response", "Action completed.")
    
    memory_store.log_interaction(role="assistant", content=response_text)
    await ws_manager.broadcast("response", {"text": response_text, "status": "completed"})

    return {
        "success": result.get("success", True),
        "query": req.command,
        "response": response_text,
        "text": response_text,
        "speech": response_text,
        "status": "completed",
        "tools_called": result.get("tools_called", [])
    }


@app.post("/api/volume")
async def handle_volume(req: VolumeRequest):
    if req.level is not None:
        res = await mcp_bridge.call_tool("set_volume", {"level": req.level})
    elif req.action == "up":
        res = await mcp_bridge.call_tool("change_volume", {"delta": 10})
    elif req.action == "down":
        res = await mcp_bridge.call_tool("change_volume", {"delta": -10})
    else:
        res = {"success": False, "error": "Invalid volume action"}
    return res


@app.post("/api/brightness")
async def handle_brightness(req: BrightnessRequest):
    if req.level is not None:
        res = await mcp_bridge.call_tool("set_brightness", {"level": req.level})
    else:
        res = {"success": False, "error": "Invalid brightness level"}
    return res


@app.get("/api/memory/profile")
async def get_user_profile():
    return {
        "success": True,
        "profile": memory_store.get_all_preferences(),
        "recent_history": memory_store.get_recent_history(limit=5)
    }


@app.post("/api/memory/preference")
async def set_user_preference(key: str, value: str):
    memory_store.set_preference(key, value)
    return {"success": True, "key": key, "value": value}


@app.get("/api/tools")
async def list_available_tools():
    return {
        "success": True,
        "tools": mcp_bridge.get_openai_tools()
    }
