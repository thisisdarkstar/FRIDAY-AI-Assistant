"""
FRIDAY System & Telemetry Router.
Provides hardware telemetry (CPU, RAM, Battery, Disk), audio/brightness controls, and system state.
"""

import asyncio
import logging
import psutil
from typing import Any, Dict, Optional
from fastapi import APIRouter, Depends, Request

from backend.server.security import verify_security_token
from backend.tools.desktop import get_system_telemetry, set_volume, set_brightness

logger = logging.getLogger(__name__)

system_router = APIRouter(tags=["System"])


@system_router.get("/api/health")
async def health_check():
    """System health check endpoint."""
    return {
        "status": "healthy",
        "system": "FRIDAY AI Assistant",
        "version": "2.1.0"
    }


@system_router.get("/api/telemetry")
async def fetch_telemetry():
    """Fetch live hardware telemetry asynchronously."""
    telemetry = await asyncio.to_thread(get_system_telemetry)
    return {"success": True, "telemetry": telemetry}


@system_router.get("/api/system")
async def get_system_status():
    """Get system telemetry and hardware metrics directly."""
    return await asyncio.to_thread(get_system_telemetry)


@system_router.post("/api/volume", dependencies=[Depends(verify_security_token)])
async def control_volume(req: Request):
    """Set system audio volume."""
    body = await req.json()
    level = body.get("level", 50)
    res = await asyncio.to_thread(set_system_volume, level)
    return res


@system_router.post("/api/brightness", dependencies=[Depends(verify_security_token)])
async def control_brightness(req: Request):
    """Set screen brightness level."""
    body = await req.json()
    level = body.get("level", 80)
    res = await asyncio.to_thread(set_screen_brightness, level)
    return res


@system_router.get("/api/system/processes")
async def list_processes(limit: int = 20):
    """List top running processes by memory usage."""
    def _get_procs():
        procs = []
        for p in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
            try:
                procs.append(p.info)
            except Exception:
                pass
        procs.sort(key=lambda x: x.get('memory_percent') or 0, reverse=True)
        return procs[:limit]

    procs = await asyncio.to_thread(_get_procs)
    return {"success": True, "processes": procs}
