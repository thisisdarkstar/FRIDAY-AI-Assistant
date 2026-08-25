"""
FRIDAY Voice Pipeline Module
"""

from backend.voice.vad import SileroVoiceDetector
from backend.voice.wake_word import FridayWakeWordDetector
from backend.voice.kokoro_tts import KokoroTTSEngine, kokoro_tts
from backend.voice.engine import VoicePipelineEngine, voice_engine
from backend.voice.streaming_pipeline import StreamingVoicePipeline, streaming_voice_pipeline, SentenceStreamAggregator

__all__ = [
    "SileroVoiceDetector",
    "FridayWakeWordDetector",
    "KokoroTTSEngine",
    "kokoro_tts",
    "VoicePipelineEngine",
    "voice_engine",
    "StreamingVoicePipeline",
    "streaming_voice_pipeline",
    "SentenceStreamAggregator",
]
