"""
Core Module - STT, TTS, and LLM clients
"""

from backend.core.stt import SpeechToText
from backend.core.tts import speak, stop
from backend.core.llm import get_llm_client

__all__ = ["SpeechToText", "speak", "stop", "get_llm_client"]
