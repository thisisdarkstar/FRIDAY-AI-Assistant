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
        device: Optional[str] = None,
        compute_type: Optional[str] = None
    ):
        self.sample_rate = sample_rate
        self.vad = SileroVoiceDetector(sample_rate=self.sample_rate)
        self.wake_detector = FridayWakeWordDetector(
            wake_words=["hey_friday", "friday"],
            threshold=0.5,
            on_wake_callback=self.on_wake_word_triggered
        )
        self.wake_word_detector = self.wake_detector
        self.whisper_model_size = whisper_model_size or os.getenv("FRIDAY_WHISPER_MODEL", "small.en")
        self.device = device or os.getenv("FRIDAY_WHISPER_DEVICE", "auto")
        self.compute_type = compute_type or os.getenv("FRIDAY_WHISPER_COMPUTE", "auto")
        
        self.stt_model = None
        self.is_stt_available = False
        self._stt_unavailable_reason = None
        self._stt_last_load_attempt = 0.0
        self._stt_retry_delay = 1.0
        self._stt_lock = threading.Lock()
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
                import ctranslate2
                from faster_whisper import WhisperModel

                if os.name == "nt":
                    try:
                        import site
                        for sp in site.getsitepackages():
                            for sub in ("nvidia\\cublas\\bin", "nvidia\\cudnn\\bin", "ctranslate2"):
                                dll_dir = os.path.join(sp, sub)
                                if os.path.isdir(dll_dir):
                                    os.add_dll_directory(dll_dir)
                                    if dll_dir not in os.environ.get("PATH", ""):
                                        os.environ["PATH"] = dll_dir + os.pathsep + os.environ.get("PATH", "")
                    except Exception:
                        pass

                target_device = self.device
                target_compute = self.compute_type
                if target_device == "auto":
                    has_cuda = False
                    try:
                        has_cuda = ctranslate2.get_cuda_device_count() > 0
                    except Exception:
                        has_cuda = False
                    target_device = "cuda" if has_cuda else "cpu"
                if target_compute == "auto":
                    target_compute = "int8_float16" if target_device == "cuda" else "int8"

                logger.info(
                    f"Loading faster-whisper model ({self.whisper_model_size}) on {target_device} ({target_compute}) "
                    f"(attempt {attempt + 1}/{max_retries})..."
                )
                try:
                    self.stt_model = WhisperModel(
                        self.whisper_model_size,
                        device=target_device,
                        compute_type=target_compute,
                        cpu_threads=min(8, os.cpu_count() or 4),
                    )
                except Exception as dev_err:
                    if target_device == "cuda":
                        logger.warning(f"CUDA Whisper load failed ({dev_err}); falling back to CPU int8.")
                        target_device = "cpu"
                        target_compute = "int8"
                        self.stt_model = WhisperModel(
                            self.whisper_model_size,
                            device="cpu",
                            compute_type="int8",
                            cpu_threads=min(8, os.cpu_count() or 4),
                        )
                    else:
                        raise

                # Warm up CUDA/CPU kernels with a real non-silent tone to verify cublas/cudnn DLLs
                try:
                    t_arr = np.linspace(0, 0.35, 5600, dtype=np.float32)
                    _warmup_audio = (0.08 * np.sin(2 * np.pi * 440.0 * t_arr)).astype(np.float32)
                    _segs, _ = self.stt_model.transcribe(_warmup_audio, beam_size=1, language="en", vad_filter=False)
                    list(_segs)
                except Exception as warm_err:
                    if target_device == "cuda":
                        logger.warning(f"CUDA Whisper kernel warmup failed ({warm_err}); falling back to CPU int8.")
                        target_device = "cpu"
                        target_compute = "int8"
                        self.stt_model = WhisperModel(
                            self.whisper_model_size,
                            device="cpu",
                            compute_type="int8",
                            cpu_threads=min(8, os.cpu_count() or 4),
                        )
                    else:
                        logger.debug(f"CPU Whisper warmup note: {warm_err}")

                self.device = target_device
                self.compute_type = target_compute

                self.is_stt_available = True
                self._stt_unavailable_reason = None
                self._stt_retry_delay = 1.0
                logger.info(f"faster-whisper loaded and warmed up on {target_device} ({target_compute}).")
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

    def _clean_and_normalize_transcript(self, text: str) -> str:
        """
        Sanitize and normalize raw STT transcripts:
        1. Strip Whisper noise tokens, bracketed artifacts, and parenthetical sound cues ([BLANK_AUDIO], (cough), etc.).
        2. Filter out non-speech silence strings or punctuation-only hallucinations.
        3. Correct common phonetic variations and accent nuances in Indian English speech.
        """
        import re
        if not text:
            return ""

        # 1. Strip bracketed [BLANK_AUDIO], [silence], [laughter] and parenthetical (cough), (music), etc.
        clean = re.sub(r'\[[^\]]*\]', '', text)
        clean = re.sub(r'\([^\)]*\)', '', clean)

        # 2. Normalize whitespace & collapse Whisper repetition loops (e.g. "Friday, Friday, Friday, ...")
        clean = re.sub(r'\s+', ' ', clean).strip()
        clean = re.sub(r'\b([\w\'\-]+)\b(?:[,\s]+\1\b){2,}', r'\1', clean, flags=re.IGNORECASE)
        clean = re.sub(r'(\b[\w\'\-]+\b(?:[,\s]+\b[\w\'\-]+\b){1,2}?)(?:[,\s]+\1){2,}', r'\1', clean, flags=re.IGNORECASE)
        clean = re.sub(r'\s+', ' ', clean).strip(' ,')

        # 3. Discard if no alphanumeric words remain (e.g. only dots, dashes, commas, or empty)
        if not re.search(r'[a-zA-Z0-9]', clean):
            return ""

        # Phonetic variants for assistant name & common desktop targets
        clean = re.sub(r'\b(hey\s+)?(fraiday|fridey|frieday|priday|fryday|frayday|fridy|bright\s+day)\b', 'Friday', clean, flags=re.IGNORECASE)
        clean = re.sub(r'\b(anti\s*gravity|antigravity\s+i\s*d\s*e)\b', 'Antigravity', clean, flags=re.IGNORECASE)
        clean = re.sub(r'\bstand\s+by\b', 'standby', clean, flags=re.IGNORECASE)
        # Common apps and websites
        clean = re.sub(r'\b(u\s*tube|you\s*tube|ytube)\b', 'YouTube', clean, flags=re.IGNORECASE)
        clean = re.sub(r'\b(whats\s*app|whatsaap|whatapp)\b', 'WhatsApp', clean, flags=re.IGNORECASE)
        clean = re.sub(r'\b(v\s*s\s*code|visual\s*studio\s*code)\b', 'VS Code', clean, flags=re.IGNORECASE)
        clean = re.sub(r'\b(google\s*crome|crome)\b', 'Google Chrome', clean, flags=re.IGNORECASE)
        clean = re.sub(r'\b(drave|brav)\b', 'Brave', clean, flags=re.IGNORECASE)
        clean = re.sub(r'\bnote\s+pad\b', 'Notepad', clean, flags=re.IGNORECASE)
        clean = re.sub(r'\bnightlight\b', 'night light', clean, flags=re.IGNORECASE)
        clean = re.sub(r'\bin\s+z\b(?=\s*[.!?]?$)', 'in Zed', clean, flags=re.IGNORECASE)
        # System actions
        clean = re.sub(r'\b(screnshot|screen\s*shot)\b', 'screenshot', clean, flags=re.IGNORECASE)
        clean = re.sub(r'\b(shut\s*dwn|shut\s*down)\b', 'shutdown', clean, flags=re.IGNORECASE)
        clean = re.sub(r'\b(ivernet|ivernate|ivanate|ibernate|hibernet|high\s*burn\s*ate)\b', 'hibernate', clean, flags=re.IGNORECASE)
        clean = re.sub(r'\bi\s+can\s+net\b(?=\s+(?:the\s+|my\s+)?(?:pc|system|computer|laptop)\b)', 'hibernate', clean, flags=re.IGNORECASE)

        return clean.strip()

    def _normalize_indian_english_transcript(self, text: str) -> str:
        """Backwards compatibility alias for _clean_and_normalize_transcript."""
        return self._clean_and_normalize_transcript(text)

    def transcribe_chunk(self, pcm_audio: np.ndarray) -> str:
        """
        Transcribe PCM audio buffer into text using faster-whisper
        with RMS energy gating, segment confidence filtering, and hallucination suppression.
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

            if len(audio_float) < 3200:  # < 0.2s at 16kHz
                return ""

            rms = float(np.sqrt(np.mean(audio_float ** 2)))
            if rms < 0.008:
                return ""

            beam_size = max(1, int(os.getenv("FRIDAY_WHISPER_BEAM_SIZE", "1")))
            domain_prompt = (
                "Hey Friday, standby, scroll down, scroll up, open Brave, Edge, Chrome, "
                "WhatsApp, Antigravity, VS Code, YouTube, terminal, first screen, second screen, third screen."
            )

            with self._stt_lock:
                segments, _ = self.stt_model.transcribe(
                    audio_float,
                    beam_size=beam_size,
                    best_of=1,
                    temperature=0.0,
                    language="en",
                    initial_prompt=domain_prompt,
                    hotwords="Friday, standby, Brave, Edge, Chrome, Notepad, YouTube, WhatsApp, VS Code, Antigravity, Zed, Spotify, Bluetooth, Night Light, brightness, volume, timer, alarm, workspace, hibernate, shutdown, restart, lock, confirm, cancel, screens, monitors",
                    condition_on_previous_text=False,
                    no_speech_threshold=0.55,
                    log_prob_threshold=-0.85,
                    compression_ratio_threshold=2.2,
                    vad_filter=True,
                    vad_parameters=dict(
                        min_silence_duration_ms=180,
                        min_speech_duration_ms=180,
                        speech_pad_ms=150,
                    ),
                )

                valid_parts = []
                max_no_speech = 0.0
                for seg in segments:
                    no_sp = getattr(seg, "no_speech_prob", 0.0) or 0.0
                    avg_lp = getattr(seg, "avg_logprob", 0.0) or 0.0
                    max_no_speech = max(max_no_speech, no_sp)
                    if no_sp > 0.6 or avg_lp < -0.85:
                        continue
                    txt = (seg.text or "").strip()
                    if txt:
                        valid_parts.append(txt)

            raw_text = " ".join(valid_parts).strip()
            if not raw_text:
                return ""

            cleaned = self._clean_and_normalize_transcript(raw_text)
            normalized = cleaned.lower().strip(" .,!?;:\"'")
            phantom_phrases = {
                "thank you", "thanks", "thanks for watching", "thank you for watching",
                "you", "bye", "bye bye", "subscribe", "subtitles", "subtitle",
                "friday ai voice assistant", "clear conversational english",
                "hey friday, standby, scroll down, scroll up, open brave, edge, chrome, whatsapp, antigravity, vs code, youtube, terminal, first screen, second screen, third screen",
            }
            duration_s = len(audio_float) / 16000.0
            if (
                normalized in phantom_phrases
                or (len(normalized) >= 24 and normalized in domain_prompt.lower())
            ) and (duration_s < 1.8 or max_no_speech > 0.3):
                logger.debug(f"[STT] Suppressed Whisper phantom hallucination: '{cleaned}'")
                return ""

            return cleaned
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
            if not text or not text.strip() or text == "[speech engine unavailable]":
                logger.debug("[STT] Ignored blank or noise-only transcription.")
                return None
            logger.info(f"User Transcribed: '{text}'")
            return text

        return None


# Global voice engine instance
voice_engine = VoicePipelineEngine()
