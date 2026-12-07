"""
FRIDAY System & Telemetry Router.
Provides hardware telemetry (CPU, RAM, Battery, Disk), audio/brightness controls, and system state.
"""

import asyncio
import logging
import psutil
from typing import Any, Dict, Optional
from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel

from backend.memory.store import memory_store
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
    res = await asyncio.to_thread(set_volume, level)
    return res


@system_router.post("/api/brightness", dependencies=[Depends(verify_security_token)])
async def control_brightness(req: Request):
    """Set screen brightness level."""
    body = await req.json()
    level = body.get("level", 80)
    res = await asyncio.to_thread(set_brightness, level)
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


@system_router.get("/api/daily/status")
async def get_daily_status():
    """Return live subsystem health, Second Brain status, undo/rules, and command cache stats."""
    from backend.agent.core import friday_agent
    from backend.core.undo import peek_undo
    from backend.memory.learned_rules import list_rules
    from backend.memory.second_brain import get_second_brain_dir
    from backend.utils.clipboard_sentry import clipboard_sentry
    from backend.voice.engine import voice_engine

    sb_dir = get_second_brain_dir()
    cache_stats = memory_store.get_command_cache_stats()
    rules = list_rules(active_only=False)
    return {
        "success": True,
        "stt": {
            "available": bool(voice_engine.is_stt_available),
            "device": getattr(voice_engine, "device", "unknown"),
            "compute_type": getattr(voice_engine, "compute_type", "unknown"),
        },
        "model": {
            "name": friday_agent.model_name,
            "provider": friday_agent.provider,
        },
        "second_brain": {
            "configured": sb_dir is not None,
            "path": str(sb_dir) if sb_dir else "",
        },
        "command_cache": cache_stats,
        "undo_peek": peek_undo(),
        "learned_rules_count": len([r for r in rules if r.get("active")]),
        "clipboard_sentry_enabled": bool(clipboard_sentry.is_running or memory_store.get_preference("clipboard_sentry_enabled", False)),
    }


class SecondBrainConfigRequest(BaseModel):
    folder_path: str
    create_structure: bool = True


@system_router.post("/api/daily/second-brain", dependencies=[Depends(verify_security_token)])
async def configure_second_brain_endpoint(req: SecondBrainConfigRequest):
    """Configure or disconnect the local Markdown Second Brain vault."""
    from backend.memory.second_brain import configure_second_brain_dir
    return await asyncio.to_thread(
        configure_second_brain_dir,
        folder_path=req.folder_path,
        create_structure=req.create_structure,
    )


@system_router.post("/api/daily/cache/clear", dependencies=[Depends(verify_security_token)])
async def clear_command_cache_endpoint():
    """Clear the verified command replay cache."""
    deleted = memory_store.clear_command_cache()
    return {"success": True, "deleted": deleted}


class LearnedRuleRequest(BaseModel):
    rule: str
    category: str = "general"


class ClipboardToggleRequest(BaseModel):
    enabled: bool


@system_router.get("/api/daily/rules")
async def get_learned_rules_endpoint():
    from backend.memory.learned_rules import list_rules
    return {"success": True, "rules": list_rules(active_only=False)}


@system_router.post("/api/daily/rules", dependencies=[Depends(verify_security_token)])
async def add_learned_rule_endpoint(req: LearnedRuleRequest):
    from backend.memory.learned_rules import add_rule
    return add_rule(rule_text=req.rule, category=req.category)


@system_router.post("/api/daily/rules/{rule_id}/toggle", dependencies=[Depends(verify_security_token)])
async def toggle_learned_rule_endpoint(rule_id: str):
    from backend.memory.learned_rules import toggle_rule
    return toggle_rule(rule_id)


@system_router.delete("/api/daily/rules/{rule_id}", dependencies=[Depends(verify_security_token)])
async def delete_learned_rule_endpoint(rule_id: str):
    from backend.memory.learned_rules import delete_rule
    return delete_rule(rule_id)


@system_router.post("/api/daily/clipboard-sentry", dependencies=[Depends(verify_security_token)])
async def toggle_clipboard_sentry_endpoint(req: ClipboardToggleRequest):
    from backend.utils.clipboard_sentry import clipboard_sentry
    memory_store.set_preference("clipboard_sentry_enabled", bool(req.enabled))
    if req.enabled:
        clipboard_sentry.start(asyncio.get_running_loop())
    else:
        clipboard_sentry.stop()
    return {"success": True, "enabled": bool(req.enabled)}


@system_router.get("/api/daily/refinement-log")
async def get_refinement_log_endpoint(limit: int = 50):
    """Return recorded v10 routing failures and fast-path rescues for fine-tuning."""
    from backend.memory.refinement_log import read_refinement_cases
    return {"success": True, **read_refinement_cases(limit=limit)}
