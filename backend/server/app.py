"""
FRIDAY Async Core Server - FastAPI Gateway.
Modular, high-performance async server coordinating WebSockets, REST domain routers, and Desktop HUD.
"""

import asyncio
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
from backend.server.security import ALLOWED_ORIGINS, verify_websocket_credentials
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


# --- Background Maintenance ---

MEMORY_MAINTENANCE_INTERVAL_S = float(os.getenv("FRIDAY_MEMORY_MAINTENANCE_INTERVAL_S", "21600"))  # 6h


async def _memory_maintenance_loop():
    """Keep conversation-history growth bounded during long-running sessions."""
    import asyncio

    from backend.memory.store import memory_store

    while True:
        try:
            await asyncio.sleep(MEMORY_MAINTENANCE_INTERVAL_S)
            await asyncio.to_thread(memory_store.run_maintenance)
        except asyncio.CancelledError:
            raise
        except Exception as e:
            logger.warning(f"Periodic memory maintenance failed: {e}")


@app.on_event("startup")
async def _start_background_maintenance():
    import asyncio

    from backend.memory.store import memory_store

    try:
        await asyncio.to_thread(memory_store.run_maintenance)
    except Exception as e:
        logger.warning(f"Startup memory maintenance skipped: {e}")

    app.state.maintenance_task = asyncio.create_task(_memory_maintenance_loop())

    # Pre-warm faster-whisper STT in background so the first voice command has zero cold-load lag
    try:
        from backend.voice.engine import voice_engine
        asyncio.get_running_loop().run_in_executor(None, voice_engine._init_stt)
    except Exception as e:
        logger.debug(f"STT background pre-warm skipped: {e}")

    # Pre-cache common short TTS confirmations in background (< 1ms playback)
    async def _prewarm_tts_cache():
        try:
            from backend.voice.kokoro_tts import kokoro_tts
            common_phrases = [
                "Yes, I am here.",
                "Done.",
                "On it.",
                "Okay, cancelled.",
                "Opened Notepad and typed that for you.",
                "Volume updated.",
                "Audio muted.",
                "Audio unmuted.",
            ]
            for phrase in common_phrases:
                await kokoro_tts.synthesize(phrase)
        except Exception:
            pass

    app.state.tts_prewarm_task = asyncio.create_task(_prewarm_tts_cache())

    # Pre-warm local Ollama router model into VRAM so first voice command has zero 28s cold-load lag
    async def _prewarm_ollama_model():
        try:
            from backend.agent.core import friday_agent
            if "ollama" not in str(friday_agent.provider).lower():
                return
            import urllib.request
            import json
            def _warm():
                req = urllib.request.Request(
                    "http://127.0.0.1:11434/api/generate",
                    data=json.dumps({
                        "model": friday_agent.model_name,
                        "prompt": "",
                        "keep_alive": "30m",
                    }).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                )
                with urllib.request.urlopen(req, timeout=45) as resp:
                    resp.read()
            await asyncio.to_thread(_warm)
            logger.info(f"[Startup] Pre-warmed Ollama model '{friday_agent.model_name}' in VRAM (keep_alive=30m).")
        except Exception as e:
            logger.debug(f"[Startup] Ollama pre-warm note: {e}")

    app.state.ollama_prewarm_task = asyncio.create_task(_prewarm_ollama_model())

    # Start opt-in Clipboard Sentry if enabled in preferences
    try:
        if memory_store.get_preference("clipboard_sentry_enabled", False):
            from backend.utils.clipboard_sentry import clipboard_sentry
            clipboard_sentry.start(asyncio.get_running_loop())
    except Exception:
        pass

    # Start Proactive Calendar Alerts background loop (1h / 15m / NOW windows)
    try:
        from backend.background.proactive_events import proactive_calendar_loop
        app.state.proactive_calendar_task = asyncio.create_task(proactive_calendar_loop(60))
    except Exception as e:
        logger.debug(f"[Startup] Proactive calendar loop note: {e}")


@app.on_event("shutdown")
async def _stop_background_maintenance():
    for attr in ("maintenance_task", "proactive_calendar_task"):
        task = getattr(app.state, attr, None)
        if task:
            task.cancel()
    try:
        from backend.utils.clipboard_sentry import clipboard_sentry
        clipboard_sentry.stop()
    except Exception:
        pass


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
    # This channel executes agent commands, so it is a remote-control interface for the machine.
    # It previously accepted any local connection with no authentication at all.
    if not verify_websocket_credentials(websocket):
        await websocket.close(code=1008, reason="Missing or invalid session token.")
        return

    await ws_manager.connect(websocket)
    active_tasks = set()
    try:
        while True:
            data = await websocket.receive_json()
            event_type = data.get("type", "unknown")
            payload = data.get("data", {})

            if event_type == "ping":
                await ws_manager.send_to(websocket, "pong", {"timestamp": time.time()})
            elif event_type == "command":
                cmd = payload.get("command", "")
                from backend.observability import new_request_id
                new_request_id("ws")
                logger.info(f"Received WS command: {cmd}")
                await ws_manager.broadcast("status", {"state": "thinking", "query": cmd})

                async def _run_ws_command(c: str):
                    try:
                        from backend.agent.core import friday_agent
                        result = await friday_agent.run_step(c)
                        response_text = result.get("response", "Done.")
                        await ws_manager.broadcast("response", {
                            "text": response_text,
                            "status": "completed"
                        })
                    except asyncio.CancelledError:
                        logger.info(f"WS command task for '{c}' was cancelled.")
                        await ws_manager.broadcast("status", {"state": "cancelled", "query": c})
                        raise
                    except Exception as ex:
                        logger.error(f"Error in WS command task: {ex}")
                        await ws_manager.broadcast("response", {
                            "text": f"Error: {ex}",
                            "status": "error"
                        })
                    finally:
                        await ws_manager.broadcast("status", {"state": "idle"})

                task = asyncio.create_task(_run_ws_command(cmd))
                active_tasks.add(task)
                task.add_done_callback(active_tasks.discard)
    except WebSocketDisconnect:
        for t in list(active_tasks):
            if not t.done():
                t.cancel()
        await ws_manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        for t in list(active_tasks):
            if not t.done():
                t.cancel()
        await ws_manager.disconnect(websocket)
