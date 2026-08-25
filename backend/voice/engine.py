"""
FRIDAY Full-Duplex Voice Pipeline Engine
Coordinates continuous Wake Word detection ("Friday") -> Silero VAD v5 chunking -> faster-whisper STT -> Agent -> Kokoro-82M TTS with instant Barge-In.
"""

import asyncio
import logging
import os
import threading
import time
import numpy as np
from typing import Callable, Optional

from backend.voice.vad import SileroVoiceDetector
from backend.voice.wake_word import FridayWakeWordDetector
from backend.voice.kokoro_tts import kokoro_tts
from backend.agent.core import friday_agent

logger = logging.getLogger(__name__)


class VoicePipelineEngine:
    """
    Full-duplex voice pipeline coordinator.
    Listens for 'Friday' wake word, records speech with VAD, transcribes via faster-whisper,
    and speaks via Kokoro-82M TTS with immediate barge-in interruption on user speech.
    """

    def __init__(
        self,
        sample_rate: int = 16000,
        whisper_model_size: str = "base.en",
        device: str = "cpu",
        compute_type: str = "int8"
    ):
        self.sample_rate = sample_rate
        self.vad = SileroVoiceDetector(sample_rate=self.sample_rate)
        self.wake_detector = FridayWakeWordDetector(
            wake_words=["hey_friday", "friday"],
            threshold=0.5,
            on_wake_callback=self.on_wake_word_triggered
        )
        self.whisper_model_size = whisper_model_size
        self.device = device
        self.compute_type = compute_type
        
        self.stt_model = None
        self.is_running = False
        self.is_speaking = False
        self.is_listening_for_command = False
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

    def on_wake_word_triggered(self) -> None:
        """Invoked when 'Friday' or 'Hey Friday' is detected."""
        logger.info("[Wake Word] 'Friday' detected! Activating active listening mode.")
        self.is_listening_for_command = True
        self.stop_tts()

    def on_barge_in(self) -> None:
        """Called immediately when user voice onset is detected while assistant is speaking."""
        if self.is_speaking:
            logger.info("[Barge-In] User voice onset detected! Stopping audio playback immediately.")
            self.stop_tts()

    def stop_tts(self) -> None:
        """Interrupt and stop any active audio playback instantly."""
        self.is_speaking = False
        kokoro_tts.interrupt()

    def speak(self, text: str, voice: Optional[str] = None) -> None:
        """Synthesize and play audio response using Kokoro-82M / Edge-TTS."""
        if not text.strip():
            return
        self.is_speaking = True
        logger.info(f"FRIDAY Speaking: '{text}'")
        kokoro_tts.speak_sync(text, voice=voice)
        self.is_speaking = False

    def transcribe_chunk(self, pcm_audio: np.ndarray) -> str:
        """Transcribe PCM audio buffer into text using faster-whisper."""
        self._init_stt()
        if self.stt_model is None:
            return ""
        try:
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

    def process_audio_stream_chunk(self, audio_chunk_16k: np.ndarray) -> Optional[str]:
        """
        Process incoming live 16kHz audio chunk through the full duplex pipeline:
        1. Check Barge-In (interrupt speech if user speaks).
        2. Check Wake Word if idle.
        3. Buffer command audio via VAD and transcribe when silence occurs.
        """
        # 1. Barge-In check
        is_speech = self.vad.is_speech_chunk(audio_chunk_16k)
        if is_speech and self.is_speaking:
            self.on_barge_in()

        # 2. Wake word detection
        if not self.is_listening_for_command:
            wake_hit = self.wake_detector.process_audio_frame(audio_chunk_16k)
            if wake_hit:
                self.is_listening_for_command = True
            return None

        # 3. Active speech capture
        complete_phrase = self.vad.feed_audio_chunk(audio_chunk_16k)
        if complete_phrase is not None:
            self.is_listening_for_command = False
            text = self.transcribe_chunk(complete_phrase)
            logger.info(f"User Transcribed: '{text}'")
            return text

        return None


# Global voice engine instance
voice_engine = VoicePipelineEngine()
