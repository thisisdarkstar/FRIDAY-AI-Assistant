"""
FRIDAY Agent & Model Orchestration Router.
Handles command execution, model switching, history retrieval, and session state.
"""

import asyncio
import logging
import os
import re
import time
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel

from backend.agent.core import friday_agent
from backend.memory.store import memory_store
from backend.server.security import verify_security_token
from backend.server.websocket_manager import ws_manager

logger = logging.getLogger(__name__)

agent_router = APIRouter(tags=["Agent"])


class CommandRequest(BaseModel):
    command: Optional[str] = None
    query: Optional[str] = None
    text: Optional[str] = None
    source: Optional[str] = "web"
    stream: Optional[bool] = True
    speak: Optional[bool] = False
    client_tts: Optional[bool] = False


class CustomProviderRequest(BaseModel):
    id: Optional[str] = None
    name: str
    base_url: str
    model_name: str
    api_key: Optional[str] = None
    models: Optional[List[str]] = None


class TestCustomProviderRequest(BaseModel):
    base_url: str
    model_name: Optional[str] = None
    api_key: Optional[str] = None


@agent_router.post("/api/command", dependencies=[Depends(verify_security_token)])
async def handle_command(req: CommandRequest, request: Request):
    """Execute user command through the multi-turn agent core with disconnect cancellation."""
    query = req.command or req.query or req.text or ""
    if not query.strip():
        return {"success": False, "error": "Empty command query provided"}

    from backend.observability import new_request_id, get_request_id
    request_id = new_request_id("cmd")
    logger.info(f"[AgentRouter] Handling command: '{query}'")

    # Broadcast user query to active WebSocket clients
    await ws_manager.broadcast("user_query", {"query": query, "source": req.source})
    await ws_manager.broadcast("status", {"state": "thinking"})

    # Log to persistent SQLite memory
    memory_store.log_interaction(role="user", content=query)

    # Run step through agent as a cancellable background task (Item 3.8)
    t0 = time.perf_counter()
    agent_task = asyncio.create_task(friday_agent.run_step(query))
    try:
        if request is not None:
            while not agent_task.done():
                if await request.is_disconnected():
                    logger.warning(f"[AgentRouter] Client disconnected during command '{query}'; cancelling task.")
                    agent_task.cancel()
                    try:
                        await agent_task
                    except asyncio.CancelledError:
                        pass
                    await ws_manager.broadcast("status", {"state": "cancelled"})
                    return {"success": False, "error": "Client disconnected", "request_id": request_id}
                await asyncio.sleep(0.1)

        result = await agent_task
    except asyncio.CancelledError:
        if not agent_task.done():
            agent_task.cancel()
        await ws_manager.broadcast("status", {"state": "cancelled"})
        raise

    duration_ms = int((time.perf_counter() - t0) * 1000)

    response_text = result.get("response", "")
    tools_called = result.get("tools_called", [])

    # Log assistant response to memory
    memory_store.log_interaction(role="assistant", content=response_text)

    # Pre-register response into echo filter BEFORE audio begins
    try:
        from backend.voice.echo_filter import echo_filter
        echo_filter.record_speech(response_text)
    except Exception:
        pass

    # Broadcast assistant response to HUD clients
    await ws_manager.broadcast("agent_response", {
        "text": response_text,
        "tools_called": tools_called,
        "latency_ms": duration_ms
    })
    await ws_manager.broadcast("status", {"state": "idle"})

    # Launch streaming voice playback asynchronously so HTTP response returns with zero delay
    if req.speak and response_text:
        try:
            from backend.voice.kokoro_tts import kokoro_tts
            asyncio.create_task(kokoro_tts.speak_stream_async(response_text))
        except Exception as e:
            logger.warning(f"[AgentRouter] Failed to launch async voice task: {e}")

    if not result.get("success", True):
        await ws_manager.broadcast("task_failed", {
            "error": result.get("error") or response_text,
            "failure_type": result.get("failure_type") or "UNKNOWN",
            "recovery_history": result.get("recovery_history", []),
            "tools_called": tools_called,
            "task_id": result.get("task_id"),
        })

    return {
        "success": result.get("success", True),
        "response": response_text,
        "tools_called": tools_called,
        "latency_ms": duration_ms,
        "request_id": request_id,
        "requires_confirmation": result.get("requires_confirmation", False),
        "pending_confirmation": result.get("pending_confirmation"),
        "failure_type": result.get("failure_type"),
        "error": result.get("error"),
        "recovery_history": result.get("recovery_history", []),
        "task_id": result.get("task_id"),
        "terminal_verified": result.get("terminal_verified", False),
    }


@agent_router.get("/api/metrics")
async def get_metrics():
    """Retrieve operational metrics including per-tool success rates, latency percentiles, and failure histograms."""
    from backend.observability import get_metrics_summary
    return get_metrics_summary()


class ConfirmActionRequest(BaseModel):
    tool: str
    arguments: Optional[Dict[str, Any]] = None


@agent_router.post("/api/command/confirm", dependencies=[Depends(verify_security_token)])
async def confirm_pending_action(req: ConfirmActionRequest):
    """
    Execute a previously pending action that required user confirmation.
    The tool is executed deterministically with confirmed=true (no LLM in the loop),
    so the user's explicit consent maps directly to the exact action they were shown.
    """
    from backend.observability import new_request_id
    from backend.tools.mcp_bridge import mcp_bridge

    new_request_id("confirm")
    tool = (req.tool or "").strip()
    if not tool:
        return {"success": False, "error": "No tool specified for confirmation."}

    args = dict(req.arguments or {})
    args["confirmed"] = True

    logger.info(f"[AgentRouter] User CONFIRMED action '{tool}' with args {args}")
    result = await mcp_bridge.call_tool(tool, args)

    ok = bool(result.get("success"))
    message = result.get("message") or ("Done." if ok else result.get("error", "Action failed."))
    await ws_manager.broadcast("agent_response", {"text": message, "tools_called": [tool]})
    return {"success": ok, "response": message, "tools_called": [tool], "result": result}


@agent_router.get("/api/models")
async def get_available_models(url: Optional[str] = None):
    """List available LLM models and currently active provider/model."""
    models_list = [
        {"id": "friday:latest", "name": "FRIDAY (Ollama)", "provider": "ollama"},
        {"id": "friday-vision:latest", "name": "FRIDAY Vision (Ollama)", "provider": "ollama"},
        {"id": "gemini-auto", "name": "Gemini Reasoning (Web2API)", "provider": "openai"},
        {"id": "hermes3:latest", "name": "Hermes 3 Llama 3.1 8B (Ollama)", "provider": "ollama"},
        {"id": "hermes3:70b", "name": "Hermes 3 Llama 3.1 70B (Ollama)", "provider": "ollama"},
        {"id": "qwen2.5:7b", "name": "Qwen 2.5 7B (Ollama)", "provider": "ollama"},
        {"id": "llama-3.3-70b-versatile", "name": "Llama 3.3 70B (Groq)", "provider": "groq"},
        {"id": "qwen-2.5-coder-32b", "name": "Qwen 2.5 Coder 32B (Groq)", "provider": "groq"},
        {"id": "deepseek-r1-distill-llama-70b", "name": "DeepSeek R1 Distill 70B (Groq)", "provider": "groq"},
        {"id": "anthropic/claude-3.5-sonnet", "name": "Claude 3.5 Sonnet (OpenRouter)", "provider": "openrouter"},
        {"id": "meta-llama/llama-3.3-70b-instruct", "name": "Llama 3.3 70B Instruct (OpenRouter)", "provider": "openrouter"}
    ]

    # Include saved custom OpenAI-compatible providers
    try:
        custom_providers = memory_store.list_custom_providers()
        for cp in custom_providers:
            cp_models = cp.get("models") or [cp["model_name"]]
            primary_model = cp.get("model_name")
            ordered_models = []
            if primary_model:
                ordered_models.append(primary_model)
            for m in cp_models:
                if m and m not in ordered_models:
                    ordered_models.append(m)

            for m in ordered_models:
                models_list.append({
                    "id": m,
                    "name": f"{cp['name']} ({m})",
                    "provider": f"custom:{cp['id']}",
                    "provider_name": cp["name"],
                    "custom_id": cp["id"],
                    "base_url": cp["base_url"],
                    "is_primary": (m == primary_model),
                    "description": f"Custom OpenAI-Compatible ({cp['base_url']})"
                })
    except Exception as e:
        logger.warning(f"Could not load custom providers for models list: {e}")

    info = friday_agent.get_model_info()
    return {
        "success": True,
        "current": {
            "provider": friday_agent.provider,
            "provider_name": info.get("provider_name", friday_agent.provider.upper()),
            "model": friday_agent.model_name,
            "is_custom": info.get("is_custom", False)
        },
        "available_models": models_list
    }


@agent_router.get("/api/custom-providers")
async def list_custom_providers():
    """List all saved custom OpenAI-compatible providers with safely masked API keys."""
    try:
        providers = memory_store.list_custom_providers()
        safe_list = []
        for p in providers:
            raw_key = p.get("api_key") or ""
            masked_key = ""
            if raw_key:
                masked_key = raw_key[:4] + "..." + raw_key[-4:] if len(raw_key) > 8 else "***"
            safe_list.append({
                "id": p["id"],
                "name": p["name"],
                "base_url": p["base_url"],
                "model_name": p["model_name"],
                "models": p.get("models") or [p["model_name"]],
                "has_api_key": bool(raw_key),
                "masked_key": masked_key,
                "created_at": p["created_at"],
                "updated_at": p["updated_at"]
            })
        return {"success": True, "providers": safe_list}
    except Exception as e:
        logger.error(f"Failed to list custom providers: {e}")
        return {"success": False, "providers": [], "error": str(e)}


@agent_router.post("/api/custom-providers", dependencies=[Depends(verify_security_token)])
async def save_custom_provider(req: CustomProviderRequest):
    """Save or update a custom OpenAI-compatible provider."""
    name = req.name.strip()
    base_url = req.base_url.strip().rstrip("/")
    model_name = req.model_name.strip()

    if not name:
        raise HTTPException(status_code=400, detail="Provider name cannot be empty.")
    if not (base_url.startswith("http://") or base_url.startswith("https://")):
        raise HTTPException(status_code=400, detail="Base URL must start with http:// or https://")
    if not model_name:
        raise HTTPException(status_code=400, detail="Model name/ID cannot be empty.")

    provider_id = req.id.strip().lower() if req.id else re.sub(r'[^a-z0-9_-]+', '-', name.lower()).strip('-')
    if not provider_id:
        provider_id = f"custom-{int(time.time())}"

    saved = memory_store.save_custom_provider(
        provider_id=provider_id,
        name=name,
        base_url=base_url,
        model_name=model_name,
        api_key=req.api_key,
        models=req.models
    )

    await ws_manager.broadcast("custom_providers_updated", {"provider_id": provider_id, "name": name})

    return {"success": True, "provider": saved}


@agent_router.post("/api/custom-providers/test", dependencies=[Depends(verify_security_token)])
async def test_custom_provider(req: TestCustomProviderRequest):
    """Test connection to an OpenAI-compatible endpoint with latency measurement."""
    from openai import AsyncOpenAI
    clean_url = req.base_url.strip().rstrip("/")
    if not (clean_url.startswith("http://") or clean_url.startswith("https://")):
        return {"success": False, "error": "Base URL must start with http:// or https://"}

    client = AsyncOpenAI(
        base_url=clean_url,
        api_key=req.api_key or "dummy",
        timeout=10.0
    )

    t0 = time.perf_counter()
    try:
        # Step 1: Probe /models endpoint
        res = await client.models.list()
        dur_ms = int((time.perf_counter() - t0) * 1000)
        models_found = [m.id for m in res.data][:200] if res and hasattr(res, "data") else []
        return {
            "success": True,
            "latency_ms": dur_ms,
            "models_found": models_found,
            "message": f"Connected in {dur_ms}ms! {len(models_found)} model(s) available."
        }
    except Exception as e1:
        # Step 2: Fallback probe via chat completion if /models isn't implemented
        try:
            model_to_test = req.model_name or "default"
            t1 = time.perf_counter()
            resp = await client.chat.completions.create(
                model=model_to_test,
                messages=[{"role": "user", "content": "ping"}],
                max_tokens=2
            )
            dur_ms = int((time.perf_counter() - t1) * 1000)
            return {
                "success": True,
                "latency_ms": dur_ms,
                "models_found": [model_to_test],
                "message": f"Chat completion verified in {dur_ms}ms!"
            }
        except Exception as e2:
            dur_ms = int((time.perf_counter() - t0) * 1000)
            err_msg = str(e2) or str(e1)
            return {
                "success": False,
                "latency_ms": dur_ms,
                "error": f"Connection failed after {dur_ms}ms: {err_msg}"
            }


@agent_router.post("/api/custom-providers/{provider_id}/refresh-models", dependencies=[Depends(verify_security_token)])
async def refresh_custom_provider_models(provider_id: str):
    """Re-probe an existing custom provider's /models endpoint to refresh its available models."""
    from openai import AsyncOpenAI
    clean_id = provider_id.strip().lower()
    if clean_id.startswith("custom:"):
        clean_id = clean_id.split("custom:", 1)[1]

    provider = memory_store.get_custom_provider(clean_id)
    if not provider:
        raise HTTPException(status_code=404, detail="Provider not found.")

    client = AsyncOpenAI(
        base_url=provider["base_url"],
        api_key=provider.get("api_key") or "dummy",
        timeout=10.0
    )

    t0 = time.perf_counter()
    try:
        res = await client.models.list()
        dur_ms = int((time.perf_counter() - t0) * 1000)
        models_found = [m.id for m in res.data][:200] if res and hasattr(res, "data") else []
        if not models_found:
            models_found = [provider["model_name"]]

        # Update models in memory_store
        updated = memory_store.save_custom_provider(
            provider_id=clean_id,
            name=provider["name"],
            base_url=provider["base_url"],
            model_name=provider["model_name"],
            api_key=provider.get("api_key"),
            models=models_found
        )

        await ws_manager.broadcast("custom_providers_updated", {"provider_id": clean_id, "name": provider["name"]})

        return {
            "success": True,
            "latency_ms": dur_ms,
            "models_found": models_found,
            "provider": updated,
            "message": f"Refreshed {len(models_found)} model(s) in {dur_ms}ms."
        }
    except Exception as e:
        dur_ms = int((time.perf_counter() - t0) * 1000)
        return {
            "success": False,
            "latency_ms": dur_ms,
            "error": f"Failed to refresh models: {e}"
        }


@agent_router.delete("/api/custom-providers/{provider_id}", dependencies=[Depends(verify_security_token)])
async def delete_custom_provider(provider_id: str):
    """Delete a custom provider."""
    deleted = memory_store.delete_custom_provider(provider_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Provider not found.")

    # If current provider was using this deleted provider, fallback to ollama or groq
    if friday_agent.provider == f"custom:{provider_id}" or friday_agent.provider == provider_id:
        fallback_provider = "groq" if (os.getenv("GROQ_API_KEY") and os.getenv("GROQ_API_KEY") != "your_groq_api_key_here") else "ollama"
        fallback_model = "llama-3.3-70b-versatile" if fallback_provider == "groq" else "friday:latest"
        friday_agent.configure_model(provider=fallback_provider, model_name=fallback_model)

    await ws_manager.broadcast("custom_providers_updated", {"deleted_id": provider_id})
    return {"success": True, "message": f"Provider '{provider_id}' deleted."}


@agent_router.post("/api/settings", dependencies=[Depends(verify_security_token)])
async def update_settings(req: Request):
    """Dynamically switch active LLM provider and model."""
    body = await req.json()
    new_provider = body.get("provider")
    new_model = body.get("model")
    api_base = body.get("base_url") or body.get("api_base")
    api_key = body.get("api_key")

    from backend.agent.core import resolve_model_id
    if new_model:
        new_model = resolve_model_id(new_model)

    provider_to_use = (new_provider or friday_agent.provider).lower().strip()
    model_to_use = new_model or friday_agent.model_name

    friday_agent.configure_model(
        provider=provider_to_use,
        model_name=model_to_use,
        api_base=api_base,
        api_key=api_key
    )

    info = friday_agent.get_model_info()

    await ws_manager.broadcast("model_switched", {
        "provider": friday_agent.provider,
        "model": friday_agent.model_name,
        "provider_name": info.get("provider_name", friday_agent.provider.upper())
    })

    return {
        "success": True,
        "message": f"Settings saved. Active: {info.get('provider_name', friday_agent.provider.upper())} ({friday_agent.model_name})",
        "active_provider": friday_agent.provider,
        "active_model": friday_agent.model_name
    }


@agent_router.post("/api/test-llm", dependencies=[Depends(verify_security_token)])
async def test_llm_connection():
    """Verify connectivity with active LLM provider."""
    t0 = time.perf_counter()
    res = await friday_agent.run_step("Say 'LLM is online and ready!'")
    dur_ms = int((time.perf_counter() - t0) * 1000)

    return {
        "success": res.get("success", False),
        "latency_ms": dur_ms,
        "provider": friday_agent.provider,
        "model": friday_agent.model_name,
        "response": res.get("response", "")
    }


@agent_router.get("/api/history")
async def get_command_history(limit: int = 50):
    """Retrieve persistent conversation logs from SQLite."""
    history = memory_store.get_recent_history(limit=limit)
    return {"success": True, "history": history}


@agent_router.post("/api/history/clear", dependencies=[Depends(verify_security_token)])
@agent_router.delete("/api/history", dependencies=[Depends(verify_security_token)])
async def clear_command_history():
    """Clear all conversation history logs from SQLite."""
    memory_store.clear_conversation_history()
    return {"success": True, "message": "Conversation history cleared"}


@agent_router.get("/api/briefing")
async def get_startup_briefing():
    """Build a real daily briefing from local calendar events, active reminders, Second Brain, and telemetry."""
    from datetime import datetime
    user_name = memory_store.get_preference("user_name", "Boss")
    hour = datetime.now().hour
    greeting = "Good morning" if hour < 12 else ("Good afternoon" if hour < 17 else "Good evening")
    parts = [f"{greeting}, {user_name}."]

    # Today's calendar events
    events_count = 0
    next_event_text = ""
    try:
        from backend.tools.calendar_tools import list_calendar_events
        cal_res = await asyncio.to_thread(list_calendar_events, days_ahead=1, limit=5)
        events = cal_res.get("events", []) if isinstance(cal_res, dict) else []
        events_count = len(events)
        if events:
            first = events[0]
            title = first.get("title") or "Untitled event"
            start = (first.get("start_time") or "")[11:16]
            next_event_text = f" Next up: {title}" + (f" at {start}" if start else "") + "."
    except Exception:
        pass

    if events_count > 0:
        parts.append(f"You have {events_count} upcoming calendar event{'s' if events_count != 1 else ''}.{next_event_text}")
    else:
        parts.append("Your calendar is clear for the next 24 hours.")

    # Active reminders / timers
    reminders_count = 0
    try:
        from backend.tools.scheduler import list_reminders
        rems = await asyncio.to_thread(list_reminders)
        reminders_count = len(rems) if isinstance(rems, list) else 0
        if reminders_count > 0:
            parts.append(f"You have {reminders_count} active timer{'s' if reminders_count != 1 else ''} or reminder{'s' if reminders_count != 1 else ''}.")
    except Exception:
        pass

    # Second Brain status
    sb_connected = False
    try:
        from backend.memory.second_brain import get_second_brain_dir
        sb_connected = get_second_brain_dir() is not None
    except Exception:
        pass

    # Battery / hardware
    battery_pct = None
    try:
        from backend.tools.desktop import get_system_telemetry
        tel = await asyncio.to_thread(get_system_telemetry)
        bat = tel.get("battery") if isinstance(tel, dict) else None
        if isinstance(bat, dict) and bat.get("percent") is not None:
            battery_pct = int(bat["percent"])
    except Exception:
        pass

    status_bits = []
    if sb_connected:
        status_bits.append("Second Brain vault connected")
    if battery_pct is not None:
        status_bits.append(f"battery at {battery_pct}%")
    if status_bits:
        parts.append("System status: " + ", ".join(status_bits) + ".")

    return {
        "success": True,
        "text": " ".join(parts),
        "events_count": events_count,
        "reminders_count": reminders_count,
        "second_brain_connected": sb_connected,
        "battery_percent": battery_pct,
    }


@agent_router.get("/api/session/token")
async def get_session_token_endpoint(request: Request):
    """
    Return the per-runtime session token to LOCAL loopback clients only, so the HUD can
    attach it as X-Friday-Token on mutating requests. Rejected for non-loopback callers.
    """
    from backend.server.security import is_local_request, get_session_token
    if not is_local_request(request):
        raise HTTPException(status_code=403, detail="Local loopback only.")
    return {"success": True, "token": get_session_token()}


@agent_router.get("/api/session/state")
async def get_session_state():
    """Get active session, voice, and modal state."""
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


@agent_router.post("/api/session/clear-pending", dependencies=[Depends(verify_security_token)])
async def clear_pending_session():
    return {"success": True, "cleared": True}


@agent_router.post("/api/agent/abort", dependencies=[Depends(verify_security_token)])
async def abort_active_agent(request: Request):
    """Emergency stop: abort active TaskController task, release held keys/buttons, broadcast status."""
    from backend.utils.input_guard import input_guard
    from backend.agent.task_controller import task_controller

    reason = "Emergency stop triggered"
    try:
        body = await request.json()
        if isinstance(body, dict) and body.get("reason"):
            reason = str(body["reason"])[:160]
    except Exception:
        pass

    guard_status = input_guard.abort(reason=reason)
    task_controller.cancel_event.set()
    if task_controller.active_task is not None:
        task_controller.active_task.cancel_requested = True
        task_controller.active_task.cancellation_reason = reason

    await ws_manager.broadcast("status", {"state": "aborted", "reason": reason})
    return {"success": True, "guard": guard_status}


@agent_router.post("/api/agent/resume", dependencies=[Depends(verify_security_token)])
async def resume_agent_guard():
    """Clear emergency stop or user-takeover pause state."""
    from backend.utils.input_guard import input_guard
    guard_status = input_guard.resume()
    await ws_manager.broadcast("status", {"state": "idle"})
    return {"success": True, "guard": guard_status}


@agent_router.get("/api/agent/guard-status")
async def get_agent_guard_status():
    """Return current InputGuard emergency-stop / takeover state."""
    from backend.utils.input_guard import input_guard
    return {"success": True, "guard": input_guard.status()}


class RegionRect(BaseModel):
    x: int
    y: int
    width: int
    height: int


class RegionAskRequest(BaseModel):
    query: Optional[str] = "What is this? Explain clearly."
    region: RegionRect
    speak: Optional[bool] = True


@agent_router.post("/api/agent/region-ask", dependencies=[Depends(verify_security_token)])
async def region_ask(req: RegionAskRequest):
    """Capture a user-selected screen region, analyze it via vision LLM, and optionally speak the answer."""
    from backend.tools.vision import analyze_screen_region

    prompt = (req.query or "").strip() or "What is this? Explain clearly."
    await ws_manager.broadcast("user_query", {"query": f"[Region {req.region.width}x{req.region.height}] {prompt}", "source": "region"})
    await ws_manager.broadcast("status", {"state": "thinking"})

    memory_store.log_interaction(role="user", content=f"[Screen Region] {prompt}")
    t0 = time.perf_counter()
    res = await analyze_screen_region(
        x=req.region.x,
        y=req.region.y,
        width=req.region.width,
        height=req.region.height,
        prompt=prompt,
    )
    duration_ms = int((time.perf_counter() - t0) * 1000)

    if res.get("success"):
        ans = (res.get("analysis") or "Done.").strip()
        memory_store.log_interaction(role="assistant", content=ans)
        try:
            from backend.voice.echo_filter import echo_filter
            echo_filter.record_speech(ans)
        except Exception:
            pass
        await ws_manager.broadcast("agent_response", {
            "text": ans,
            "tools_called": ["analyze_screen_region"],
            "latency_ms": duration_ms,
        })
        await ws_manager.broadcast("status", {"state": "idle"})
        if req.speak and ans:
            try:
                from backend.voice.kokoro_tts import kokoro_tts
                asyncio.create_task(kokoro_tts.speak_stream_async(ans))
            except Exception as e:
                logger.debug(f"Region-ask TTS playback note: {e}")
        return {"success": True, "response": ans, "tools_called": ["analyze_screen_region"], "latency_ms": duration_ms}

    err = res.get("fallback_message") or res.get("error") or "Could not analyze selected region."
    await ws_manager.broadcast("status", {"state": "idle"})
    return {"success": False, "response": err, "error": err, "latency_ms": duration_ms}
