"""
Agent module for FRIDAY AI

Provides the unified agent that orchestrates all capabilities.
"""

from backend.agent.friday_agent import FridayAgent, create_agent, Intent, IntentCategory, DecisionClassifier

__all__ = ["FridayAgent", "create_agent", "Intent", "IntentCategory", "DecisionClassifier"]
