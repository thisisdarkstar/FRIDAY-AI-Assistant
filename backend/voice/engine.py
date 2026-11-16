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
        whisper_model_size: Optional[str] = None,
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
        self.wake_word_detector = self.wake_detector
        self.whisper_model_size = whisper_model_size or os.getenv("FRIDAY_WHISPER_MODEL", "base.en")
        self.device = device
        self.compute_type = compute_type
        
        self.stt_model = None
        self.is_stt_available = False
        self._stt_unavailable_reason = None
        self._stt_last_load_attempt = 0.0
        self._stt_retry_delay = 1.0
        self.is_running = False
        self.is_speaking = False
        self.is_listening_for_command = False
        self._audio_stream = None

    def _init_stt(self) -> None:
        """Lazy load faster-whisper model with exponential retry backoff."""
        if self.stt_model is not None:
            return

        now = time.time()
        if self._stt_last_load_attempt and (now - self._stt_last_load_attempt) < self._stt_retry_delay:
            return

        max_retries = 3
        base_delay = 0.5
        for attempt in range(max_retries):
            self._stt_last_load_attempt = time.time()
            try:
                from faster_whisper import WhisperModel
                logger.info(
                    f"Loading faster-whisper model ({self.whisper_model_size}) on {self.device} "
                    f"(attempt {attempt + 1}/{max_retries})..."
                )
                self.stt_model = WhisperModel(
                    self.whisper_model_size,
                    device=self.device,
                    compute_type=self.compute_type
                )
                self.is_stt_available = True
                self._stt_unavailable_reason = None
                self._stt_retry_delay = 1.0
                logger.info("faster-whisper loaded successfully.")
                return
            except Exception as e:
                self._stt_unavailable_reason = str(e)
                self.is_stt_available = False
                logger.warning(f"Attempt {attempt + 1}/{max_retries} to load faster-whisper failed: {e}")
                if attempt < max_retries - 1:
                    time.sleep(base_delay * (2 ** attempt))

        self._stt_retry_delay = min(30.0, getattr(self, "_stt_retry_delay", 1.0) * 2.0)
        logger.error(
            f"Failed to load faster-whisper after {max_retries} attempts: {self._stt_unavailable_reason}. "
            f"Next retry in {self._stt_retry_delay:.1f}s."
        )

    @property
    def is_speaking(self) -> bool:
        return kokoro_tts.is_speaking

    @is_speaking.setter
    def is_speaking(self, val: bool) -> None:
        kokoro_tts.is_speaking = val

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
        kokoro_tts.interrupt()

    def speak(self, text: str, voice: Optional[str] = None) -> None:
        """Synthesize and play audio response using pipelined sentence streaming."""
        if not text or not str(text).strip():
            return
        logger.info(f"FRIDAY Streaming Speech: '{str(text)[:80]}...'")
        kokoro_tts.speak_sync(text, voice=voice)

    def speak_stream(self, sentences_or_text, voice: Optional[str] = None) -> None:
        """Synthesize and play speech with real-time sentence pipelining."""
        kokoro_tts.speak_sync(sentences_or_text, voice=voice)

    async def speak_stream_async(self, sentences_or_text, voice: Optional[str] = None) -> bool:
        """Synthesize and play speech asynchronously with real-time sentence pipelining."""
        return await kokoro_tts.speak_stream_async(sentences_or_text, voice=voice)

    def _normalize_indian_english_transcript(self, text: str) -> str:
        """Correct common phonetic variations and accent nuances in Indian English speech."""
        import re
        if not text:
            return ""

        clean = text.strip()
        # Phonetic variants for assistant name
        clean = re.sub(r'\b(hey\s+)?(fraiday|fridey|frieday|priday|fryday)\b', 'Friday', clean, flags=re.IGNORECASE)
        # Common apps and websites
        clean = re.sub(r'\b(u\s*tube|you\s*tube|ytube)\b', 'YouTube', clean, flags=re.IGNORECASE)
        clean = re.sub(r'\b(whats\s*app|whatsaap|whatapp)\b', 'WhatsApp', clean, flags=re.IGNORECASE)
        clean = re.sub(r'\b(v\s*s\s*code|visual\s*studio\s*code)\b', 'VS Code', clean, flags=re.IGNORECASE)
        clean = re.sub(r'\b(google\s*crome|crome)\b', 'Google Chrome', clean, flags=re.IGNORECASE)
        # System actions
        clean = re.sub(r'\b(screnshot|screen\s*shot)\b', 'screenshot', clean, flags=re.IGNORECASE)
        clean = re.sub(r'\b(shut\s*dwn|shut\s*down)\b', 'shutdown', clean, flags=re.IGNORECASE)

        return clean

    def transcribe_chunk(self, pcm_audio: np.ndarray) -> str:
        """
        Transcribe PCM audio buffer into text using faster-whisper.
        Optimized specifically for Indian English pronunciation, cadence, and vocabulary.
        """
        self._init_stt()
        if self.stt_model is None:
            err = self._stt_unavailable_reason or "model failed to load"
            logger.warning(f"STT transcription called but speech engine unavailable: {err}")
            return "[speech engine unavailable]"
        try:
            if pcm_audio.dtype == np.int16:
                audio_float = pcm_audio.astype(np.float32) / 32768.0
            else:
                audio_float = pcm_audio.astype(np.float32)

            indian_english_prompt = "FRIDAY AI voice assistant, clear conversational English."

            segments, _ = self.stt_model.transcribe(
                audio_float,
                beam_size=1,
                best_of=1,
                temperature=0.0,
                language="en",
                initial_prompt=indian_english_prompt,
                condition_on_previous_text=False,
                vad_filter=True,
                vad_parameters=dict(min_silence_duration_ms=250)
            )
            raw_text = " ".join(seg.text for seg in segments).strip()
            return self._normalize_indian_english_transcript(raw_text)
        except Exception as e:
            logger.error(f"STT transcription error: {e}")
            return "[speech engine unavailable]"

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
