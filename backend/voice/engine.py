"""
FRIDAY Voice Pipeline Engine
End-to-end real-time voice loop: Audio Capture -> Silero VAD v5 -> faster-whisper STT -> Agent -> TTS with Barge-In.
"""

import asyncio
import logging
import os
import threading
import time
import numpy as np
from typing import Callable, Optional

from backend.voice.vad import SileroVoiceDetector
from backend.agent.core import friday_agent

logger = logging.getLogger(__name__)


class VoicePipelineEngine:
    """Orchestrates real-time microphone listening, VAD, STT, and TTS with barge-in support."""

    def __init__(
        self,
        sample_rate: int = 16000,
        whisper_model_size: str = "base.en",
        device: str = "cpu",
        compute_type: str = "int8"
    ):
        self.sample_rate = sample_rate
        self.vad = SileroVoiceDetector(sample_rate=self.sample_rate)
        self.whisper_model_size = whisper_model_size
        self.device = device
        self.compute_type = compute_type
        
        self.stt_model = None
        self.is_running = False
        self.is_speaking = False
        self._audio_stream = None

    def _init_stt(self) -> None:
        """Lazy load faster-whisper model."""
        if self.stt_model is None:
            try:
                from faster_whisper import WhisperModel
                logger.info(f"Loading faster-whisper model ({self.whisper_model_size}) on {self.device}...")
                self.stt_model = WhisperModel(
                    self.whisper_model_size,
                    device=self.device,
                    compute_type=self.compute_type
                )
                logger.info("faster-whisper loaded successfully.")
            except Exception as e:
                logger.error(f"Failed to load faster-whisper: {e}")

    def on_barge_in(self) -> None:
        """Called immediately when user voice onset is detected while assistant is speaking."""
        if self.is_speaking:
            logger.info("[Barge-In] User voice onset detected! Stopping audio playback immediately.")
            self.stop_tts()

    def stop_tts(self) -> None:
        """Interrupt and stop any active audio playback."""
        self.is_speaking = False
        try:
            import pygame
            if pygame.mixer.get_init():
                pygame.mixer.music.stop()
        except Exception:
            pass

    def speak(self, text: str) -> None:
        """Synthesize and play audio response."""
        if not text.strip():
            return
        self.is_speaking = True
        logger.info(f"Speaking: '{text}'")
        try:
            # Try edge-tts or piper fallback
            import edge_tts
            import tempfile
            import pygame

            async def _generate_audio():
                communicate = edge_tts.Communicate(text, "en-US-AriaNeural")
                with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
                    tmp_path = f.name
                await communicate.save(tmp_path)
                return tmp_path

            tmp_audio = asyncio.run(_generate_audio())
            
            if not pygame.mixer.get_init():
                pygame.mixer.init()
                
            pygame.mixer.music.load(tmp_audio)
            pygame.mixer.music.play()
            
            while pygame.mixer.music.get_busy() and self.is_speaking:
                time.sleep(0.05)
                
            try:
                os.remove(tmp_audio)
            except Exception:
                pass
        except Exception as e:
            logger.error(f"TTS playback error: {e}")
        finally:
            self.is_speaking = False

    def transcribe_chunk(self, pcm_audio: np.ndarray) -> str:
        """Transcribe PCM audio buffer into text using faster-whisper."""
        self._init_stt()
        if self.stt_model is None:
            return ""
        try:
            # Convert int16 -> float32 normalized
            if pcm_audio.dtype == np.int16:
                audio_float = pcm_audio.astype(np.float32) / 32768.0
            else:
                audio_float = pcm_audio.astype(np.float32)

            segments, _ = self.stt_model.transcribe(
                audio_float,
                beam_size=2,
                language="en",
                vad_filter=False
            )
            text = " ".join(seg.text for seg in segments).strip()
            return text
        except Exception as e:
            logger.error(f"STT transcription error: {e}")
            return ""


# Global voice engine instance
voice_engine = VoicePipelineEngine()
