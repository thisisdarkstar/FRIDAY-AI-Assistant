"""
Voice runtime controller for separate wake and command STT instances.
"""

from __future__ import annotations

import logging
import os
from typing import Callable

import numpy as np
from backend.core.stt import SpeechToText
from backend.utils.voice_normalization import contains_wake_word

logger = logging.getLogger(__name__)


def _env_with_fallback(*names: str, default: str) -> str:
    for name in names:
        value = os.getenv(name)
        if value and value.strip():
            return value.strip()
    return default


def resolve_stt_env(mode: str) -> dict[str, str]:
    normalized_mode = (mode or "command").strip().lower()
    if normalized_mode == "wake":
        return {
            "model_size": _env_with_fallback("WAKE_STT_MODEL_SIZE", "TRIGGER_MODEL_SIZE", "STT_MODEL_SIZE", default="tiny.en"),
            "device": _env_with_fallback("WAKE_STT_DEVICE", "TRIGGER_DEVICE", "STT_DEVICE", default="cpu"),
            "compute_type": _env_with_fallback("WAKE_STT_COMPUTE_TYPE", "TRIGGER_COMPUTE_TYPE", "STT_COMPUTE_TYPE", default="int8"),
        }

    return {
        "model_size": _env_with_fallback("COMMAND_STT_MODEL_SIZE", "STT_MODEL_SIZE", default="small.en"),
        "device": _env_with_fallback("COMMAND_STT_DEVICE", "STT_DEVICE", default="cpu"),
        "compute_type": _env_with_fallback("COMMAND_STT_COMPUTE_TYPE", "STT_COMPUTE_TYPE", default="int8"),
    }


class VoiceRuntime:
    def __init__(self):
        wake_config = resolve_stt_env("wake")
        command_config = resolve_stt_env("command")

        logger.info(
            "Preloading voice runtime STT models: wake=%s/%s/%s command=%s/%s/%s",
            wake_config["model_size"],
            wake_config["device"],
            wake_config["compute_type"],
            command_config["model_size"],
            command_config["device"],
            command_config["compute_type"],
        )

        self.wake_stt = SpeechToText(mode="wake", **wake_config)
        self.command_stt = SpeechToText(mode="command", **command_config)

        self._use_tiny_for_action = os.getenv("FRIDAY_TINY_STT_FOR_ACTION", "1") == "1"
        self._tiny_stt = SpeechToText(
            mode="command",
            model_size="tiny.en",
            device=command_config["device"],
            compute_type=command_config["compute_type"],
        ) if self._use_tiny_for_action else None
        if self._tiny_stt:
            logger.info("Two-stage STT enabled: tiny.en for action commands")

    def wait_for_trigger(self, trigger_word: str = "friday", confidence_threshold: float | None = None) -> bool:
        threshold = (
            confidence_threshold
            if confidence_threshold is not None
            else float(os.getenv("TRIGGER_CONFIDENCE_THRESHOLD", "0.35"))
        )
        triggered = False

        def _on_speech(text: str, confidence: float = 1.0):
            nonlocal triggered
            if not text or confidence < threshold:
                return

            sensitivity = int(os.getenv("VOICE_WAKE_SENSITIVITY", "6"))
            wake_detected = contains_wake_word(text, sensitivity=sensitivity)
            if not wake_detected and trigger_word and trigger_word.lower() != "friday":
                wake_detected = trigger_word.lower() in text.lower()

            if wake_detected:
                logger.info("Wake trigger detected: %s (%.2f)", text, confidence)
                triggered = True
                self.wake_stt.stop()

        self.wake_stt.start_listening(callback=_on_speech, mode="wake")
        return triggered

    def start_command_loop(
        self,
        callback: Callable[[str, float], None],
        on_speech_onset: Callable | None = None,
    ):
        """Begin the command-listening loop.

        Args:
            callback: Called with (transcript, confidence) for each recognised utterance.
            on_speech_onset: Optional zero-argument callable fired at VAD utterance start
                             (before Whisper transcription) — use for instant barge-in.
        """
        self.command_stt.start_listening(
            callback=callback,
            mode="command",
            on_speech_onset=on_speech_onset,
        )

    def transcribe_with_tiny(self, audio_data: np.ndarray, callback: Callable[[str, float], None]) -> None:
        """Transcribe using tiny.en model for low-latency action command detection.

        If the transcribed text looks like it needs high accuracy (chat/content/code),
        the caller should re-transcribe using self.command_stt.
        """
        if self._tiny_stt is None:
            return
        job = self._tiny_stt._build_transcription_job(callback, self._tiny_stt._current_session_token())
        self._tiny_stt._transcription_executor.submit(self._tiny_stt._transcribe_audio, audio_data, job)

    def stop(self):
        self.wake_stt.stop()
        self.command_stt.stop()
        if self._tiny_stt:
            self._tiny_stt.stop()
