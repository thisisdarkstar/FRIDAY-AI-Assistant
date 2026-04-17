"""
Core Module - STT, TTS, and LLM clients
"""

from backend.core.stt import SpeechToText
from backend.core.tts import get_status, get_voices, is_playing, speak, stop
from backend.core.llm import get_llm_client

__all__ = ["SpeechToText", "speak", "stop", "is_playing", "get_status", "get_voices", "get_llm_client"]
