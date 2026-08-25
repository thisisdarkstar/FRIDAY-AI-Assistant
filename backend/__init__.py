"""
FRIDAY AI - Backend Package
Open-Source Modern Multi-Agent Desktop Assistant.
"""

from backend.agent.core import FridayAgentCore, friday_agent
from backend.memory.store import MemoryStore, memory_store
from backend.tools.mcp_bridge import MCPBridge, mcp_bridge
from backend.voice.vad import SileroVoiceDetector
from backend.voice.engine import VoicePipelineEngine, voice_engine

__version__ = "3.0.0"
__all__ = [
    "FridayAgentCore",
    "friday_agent",
    "MemoryStore",
    "memory_store",
    "MCPBridge",
    "mcp_bridge",
    "SileroVoiceDetector",
    "VoicePipelineEngine",
    "voice_engine"
]
