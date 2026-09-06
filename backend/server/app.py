"""
FRIDAY Async Core Server - FastAPI Gateway.
Modular, high-performance async server coordinating WebSockets, REST domain routers, and Desktop HUD.
"""

import logging
import os
import time
from dotenv import load_dotenv
from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles

load_dotenv(override=True)
import backend.logging_config
from backend.server.routers import agent_router, voice_router, system_router, tools_router
from backend.server.security import ALLOWED_ORIGINS
from backend.server.websocket_manager import ws_manager

logger = logging.getLogger(__name__)

# Initialize FastAPI App
app = FastAPI(
    title="FRIDAY AI - Async Core Server",
    description="Next-Gen Personal AI Assistant Core",
    version="2.1.0"
)

# CORS Policy restricted to loopback and Tauri overlay
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Paths Configuration
base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
hud_dist_dir = os.path.join(base_dir, "apps", "desktop-ui", "dist")
hud_assets_dir = os.path.join(hud_dist_dir, "assets")
screenshots_dir = os.path.join(base_dir, "data", "screenshots")
os.makedirs(screenshots_dir, exist_ok=True)

# Mount React Desktop HUD Static Assets
if os.path.exists(hud_assets_dir):
    app.mount("/assets", StaticFiles(directory=hud_assets_dir), name="assets")

# Guard against Windows audio ducking (prevents media muting during voice interactions)
try:
    from backend.voice.audio_ducking import ensure_windows_audio_ducking_disabled
    ensure_windows_audio_ducking_disabled()
except Exception as _duck_err:
    logger.debug(f"Audio ducking setup note: {_duck_err}")

# Include Domain Routers
app.include_router(agent_router)
app.include_router(voice_router)
app.include_router(system_router)
app.include_router(tools_router)


# --- HTML Presentation Layer ---

@app.get("/", response_class=HTMLResponse)
@app.get("/hud", response_class=HTMLResponse)
async def get_desktop_hud():
    """Serve the modern React Desktop HUD with Orb Visualizer."""
    hud_index = os.path.join(hud_dist_dir, "index.html")
    if os.path.exists(hud_index):
        with open(hud_index, "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    return HTMLResponse("<h1>FRIDAY AI Desktop Server</h1><p>Desktop HUD assets not compiled. Run 'npm run build' in apps/desktop-ui.</p>")


@app.get("/sw.js")
@app.get("/static/sw.js")
async def unregister_legacy_service_worker():
    """Return an active unregistering service worker to force client caches to purge."""
    content = (
        "self.addEventListener('install', () => self.skipWaiting());\n"
        "self.addEventListener('activate', (event) => {\n"
        "  self.registration.unregister().then(() => self.clients.matchAll())\n"
        "    .then((clients) => { clients.forEach((c) => c.navigate(c.url)); });\n"
        "});\n"
    )
    return HTMLResponse(
        content=content,
        media_type="application/javascript",
        headers={"Cache-Control": "no-store, no-cache, must-revalidate"}
    )


# --- WebSocket Real-Time Event Gateway ---

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """Bidirectional WebSocket connection for live UI updates, state sync, and speech events."""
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
