"""
FRIDAY AI - Backend Package

A modular, well-structured backend for the voice-operated AI assistant.
"""

from backend.agent.friday_agent import FridayAgent, create_agent
from backend.core.model import classify_query, classify_query_detailed

__version__ = "2.0.0"
__all__ = ["FridayAgent", "create_agent", "classify_query", "classify_query_detailed"]
