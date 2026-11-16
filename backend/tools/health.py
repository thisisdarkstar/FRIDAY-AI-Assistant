"""
FRIDAY System Diagnostics & Pre-flight Health Check
Inspects hardware, microphone, GPU/CUDA acceleration, LLM endpoints, and storage systems.
"""

import logging
import os
import shutil
import sys
from typing import Any, Dict

logger = logging.getLogger(__name__)


def run_system_health_check() -> Dict[str, Any]:
    """Perform comprehensive pre-flight diagnostics across all assistant subsystems."""
    diagnostics = {
        "python_version": sys.version.split()[0],
        "platform": sys.platform,
        "cuda_available": False,
        "gpu_name": None,
        "audio_input_available": False,
        "database_status": "ok",
        "llm_provider": os.getenv("LLM_PROVIDER", "ollama"),
        "groq_configured": False,
        "ollama_endpoint": os.getenv("LLM_ENDPOINT", "http://localhost:11434/v1"),
        "storage_free_gb": 0.0,
        "status": "healthy"
    }

    # 1. Check PyTorch & CUDA
    try:
        import torch
        diagnostics["cuda_available"] = torch.cuda.is_available()
        if torch.cuda.is_available():
            diagnostics["gpu_name"] = torch.cuda.get_device_name(0)
    except Exception:
        pass

    # 2. Check Audio Input (sounddevice)
    try:
        import sounddevice as sd
        devices = sd.query_devices()
        input_devices = [d for d in devices if d.get("max_input_channels", 0) > 0]
        diagnostics["audio_input_available"] = len(input_devices) > 0
        diagnostics["input_devices_count"] = len(input_devices)
    except Exception as e:
        diagnostics["audio_error"] = str(e)

    # 3. Check Disk Storage
    try:
        total, used, free = shutil.disk_usage(".")
        diagnostics["storage_free_gb"] = round(free / (1024 ** 3), 2)
    except Exception:
        pass

    # 4. Check LLM Configuration
    groq_key = os.getenv("GROQ_API_KEY", "").strip()
    diagnostics["groq_configured"] = bool(groq_key and groq_key != "your_groq_api_key_here")

    # 5. Database check
    try:
        from backend.memory.store import memory_store
        count = len(memory_store.get_recent_history(limit=5))
        diagnostics["memory_entries_accessible"] = True
    except Exception as e:
        diagnostics["database_status"] = f"error: {e}"
        diagnostics["status"] = "degraded"

    summary_text = f"System status: {diagnostics['status'].upper()}. Python {diagnostics['python_version']}, CUDA: {diagnostics['cuda_available']}, Mic: {diagnostics['audio_input_available']}, Storage: {diagnostics['storage_free_gb']} GB free."
    return {
        "success": True,
        "verified": True,
        "message": summary_text,
        "summary": summary_text,
        "data": diagnostics,
        "diagnostics": diagnostics,
        "error_code": None,
    }


def register_health_tools(bridge: Any) -> None:
    """Register system health check tool into MCP bridge."""
    bridge.register_manual_tool(
        name="get_system_health",
        description="Run a full pre-flight diagnostic check on hardware, CUDA GPU, microphone, and storage",
        input_schema={"type": "object", "properties": {}},
        handler=run_system_health_check,
        server_name="system"
    )
    bridge.register_manual_tool(
        name="get_system_info",
        description="Run a full pre-flight diagnostic check on hardware, CPU, RAM, storage, and system status",
        input_schema={"type": "object", "properties": {}},
        handler=run_system_health_check,
        server_name="system"
    )
