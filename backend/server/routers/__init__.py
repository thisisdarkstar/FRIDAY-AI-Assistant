"""
FRIDAY Modular API Routers.
"""

from backend.server.routers.agent_router import agent_router
from backend.server.routers.voice_router import voice_router
from backend.server.routers.system_router import system_router
from backend.server.routers.tools_router import tools_router

__all__ = [
    "agent_router",
    "voice_router",
    "system_router",
    "tools_router"
]
