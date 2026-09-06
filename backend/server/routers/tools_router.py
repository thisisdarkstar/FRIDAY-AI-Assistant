"""
FRIDAY Specialized Tools & Sandbox Router.
Handles Vision analysis, Autonomous Coding, and Self-Healing Python Sandbox execution.
"""

import asyncio
import logging
from typing import Any, Dict, Optional
from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel

from backend.server.security import verify_security_token
from backend.sandbox.engine import sandbox_runtime
from backend.sandbox.self_healing import self_healing_synthesizer

logger = logging.getLogger(__name__)

tools_router = APIRouter(tags=["Tools & Sandbox"])


# --- Screen Vision ---

@tools_router.post("/api/screen/analyze", dependencies=[Depends(verify_security_token)])
async def analyze_screen_endpoint(req: Request):
    """Capture screen and analyze visually."""
    from backend.tools.vision import analyze_screen
    body = {}
    try:
        body = await req.json()
    except Exception:
        pass
    prompt = body.get("prompt", "Analyze what is on the screen right now.")
    return await analyze_screen(prompt=prompt)


# --- Autonomous Coding ---

class CodeRefactorRequest(BaseModel):
    file_path: str
    instruction: str


class CodeDebugRequest(BaseModel):
    test_command: Optional[str] = "pytest"
    target_file: Optional[str] = None
    max_attempts: Optional[int] = 3


@tools_router.post("/api/code/refactor", dependencies=[Depends(verify_security_token)])
async def refactor_code_endpoint(req: CodeRefactorRequest):
    """Autonomous code refactoring endpoint."""
    from backend.agent.coder import coding_engine
    return await coding_engine.refactor_file(file_path=req.file_path, instruction=req.instruction)


@tools_router.post("/api/code/auto-debug", dependencies=[Depends(verify_security_token)])
async def auto_debug_endpoint(req: CodeDebugRequest):
    """Autonomous error debugging endpoint."""
    from backend.agent.coder import coding_engine
    return await coding_engine.run_test_and_debug_loop(
        test_command=req.test_command or "pytest",
        target_file=req.target_file,
        max_attempts=req.max_attempts or 3
    )


# --- Self-Healing Sandbox ---

class SandboxExecRequest(BaseModel):
    code: str
    timeout_seconds: Optional[int] = 30
    auto_install_missing: Optional[bool] = True


class ToolSynthRequest(BaseModel):
    tool_name: str
    description: str
    task_goal: str
    test_inputs: Optional[Dict[str, Any]] = None


@tools_router.post("/api/sandbox/execute", dependencies=[Depends(verify_security_token)])
@tools_router.post("/api/hermes/execute", dependencies=[Depends(verify_security_token)])
async def execute_sandboxed_code(req: SandboxExecRequest):
    """Execute Python code in isolated subprocess with auto-pip dependency resolution."""
    res = await sandbox_runtime.run_code_async(
        code=req.code,
        timeout_seconds=req.timeout_seconds or 30,
        auto_install_deps=req.auto_install_missing if req.auto_install_missing is not None else True
    )
    return res.to_dict()


@tools_router.post("/api/sandbox/heal", dependencies=[Depends(verify_security_token)])
@tools_router.post("/api/hermes/synthesize-tool", dependencies=[Depends(verify_security_token)])
async def synthesize_and_heal_tool(req: ToolSynthRequest):
    """Synthesize, test-run, heal, and register a new tool dynamically."""
    from backend.agent.core import friday_agent
    res = await self_healing_synthesizer.synthesize_and_heal_tool(
        tool_name=req.tool_name,
        description=req.description,
        task_goal=req.task_goal,
        agent_core=friday_agent,
        test_inputs=req.test_inputs
    )
    return res


@tools_router.get("/api/sandbox/tools")
async def list_synthesized_tools():
    """List all dynamically synthesized and persistent sandboxed tools."""
    from backend.sandbox.tools import list_sandboxed_tools
    res = await asyncio.to_thread(list_sandboxed_tools)
    return res


# --- Timers & Alarms Management ---

class CreateTimerPayload(BaseModel):
    message: Optional[str] = "Timer"
    seconds: int


class CreateAlarmPayload(BaseModel):
    time_str: str
    message: Optional[str] = "Alarm"


@tools_router.get("/api/timers")
async def get_active_timers():
    """Get all active countdown timers and alarms with accurate live remaining seconds."""
    from backend.tools.scheduler import assistant_scheduler
    timers = assistant_scheduler.list_reminders()
    return {"success": True, "timers": timers}


@tools_router.post("/api/timers")
async def create_timer(req: CreateTimerPayload):
    """Create a new countdown timer."""
    from backend.tools.scheduler import assistant_scheduler
    res = assistant_scheduler.set_timer(message=req.message or "Timer", seconds=req.seconds)
    return res


@tools_router.post("/api/alarms")
async def create_alarm(req: CreateAlarmPayload):
    """Create a new clock-time alarm."""
    from backend.tools.scheduler import assistant_scheduler
    res = assistant_scheduler.set_alarm(time_str=req.time_str, message=req.message or "Alarm")
    return res


@tools_router.delete("/api/timers/{job_id}")
async def delete_timer(job_id: str):
    """Cancel and delete an active timer or alarm."""
    from backend.tools.scheduler import assistant_scheduler
    res = assistant_scheduler.cancel_reminder(job_id=job_id)
    return res


class TimerActionPayload(BaseModel):
    job_id: Optional[str] = "active"


@tools_router.post("/api/timers/pause")
async def pause_timer_endpoint(req: TimerActionPayload):
    """Pause an active timer."""
    from backend.tools.scheduler import assistant_scheduler
    return assistant_scheduler.pause_timer(target=req.job_id)


@tools_router.post("/api/timers/resume")
async def resume_timer_endpoint(req: TimerActionPayload):
    """Resume a paused timer."""
    from backend.tools.scheduler import assistant_scheduler
    return assistant_scheduler.resume_timer(target=req.job_id)


@tools_router.post("/api/timers/cancel")
async def cancel_timer_endpoint(req: TimerActionPayload):
    """Cancel an active timer by job_id or target."""
    from backend.tools.scheduler import assistant_scheduler
    return assistant_scheduler.cancel_timer(target=req.job_id)


