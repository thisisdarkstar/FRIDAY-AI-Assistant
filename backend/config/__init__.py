"""
Configuration module for FRIDAY AI
"""

from backend.config.llm_config import (
    LLMConfig,
    get_llm_config,
    get_provider,
    get_model,
    is_local,
    is_cloud,
    switch_llm,
)

__all__ = [
    "LLMConfig",
    "get_llm_config",
    "get_provider",
    "get_model", 
    "is_local",
    "is_cloud",
    "switch_llm",
]
