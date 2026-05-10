"""
Voice runtime controller for separate wake and command STT instances.
"""

from __future__ import annotations

import logging
import os
import threading
from typing import Callable

import numpy as np
from backend.core.stt import SpeechToText
from backend.utils.voice_normalization import contains_wake_word
from backend.utils.intent_router import route_simple_intents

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

        Two-stage STT (when FRIDAY_TINY_STT_FOR_ACTION=1, default on):
          - Each utterance is submitted to tiny.en AND small.en in parallel.
          - tiny.en (~150ms) wins immediately if its transcript matches a
            deterministic route (route_simple_intents returns routes).
          - small.en (~600ms) wins for chat / content / code / ambiguous queries.
          - A threading.Event per utterance ensures only one result is delivered.
          - This guarantees action commands feel instant while chat accuracy is
            preserved, and silent-failure edge cases fall through to small.en.
        """
        if not self._use_tiny_for_action or self._tiny_stt is None:
            # Single-stage fallback: always use command_stt (small.en).
            self.command_stt.start_listening(
                callback=callback,
                mode="command",
                on_speech_onset=on_speech_onset,
            )
            return

        def _on_utterance_flushed(audio_data: np.ndarray) -> None:
            """Parallel two-stage dispatch; first valid result wins."""
            _dispatched = threading.Event()

            def _tiny_cb(text: str, confidence: float) -> None:
                routes = route_simple_intents(text, source="voice")
                if routes and not _dispatched.is_set():
                    _dispatched.set()
                    logger.info("Two-stage STT: tiny.en action '%s' → dispatching", text)
                    callback(text, confidence)
                elif not routes:
                    logger.debug("Two-stage STT: tiny.en no route for '%s' → waiting for small.en", text)

            def _small_cb(text: str, confidence: float) -> None:
                if not _dispatched.is_set():
                    _dispatched.set()
                    logger.info("Two-stage STT: small.en dispatching '%s'", text)
                    callback(text, confidence)

            # Tiny.en — fast path for deterministic action commands.
            tiny_tok = self._tiny_stt._current_session_token()
            tiny_job = self._tiny_stt._build_transcription_job(_tiny_cb, tiny_tok)
            self._tiny_stt._transcription_executor.submit(
                self._tiny_stt._transcribe_audio, audio_data, tiny_job
            )
            # Small.en — always runs in parallel; handles chat / content / ambiguous.
            # Also serves as a silent-failure safety net if tiny.en returns nothing.
            small_tok = self.command_stt._current_session_token()
            small_job = self.command_stt._build_transcription_job(_small_cb, small_tok)
            self.command_stt._transcription_executor.submit(
                self.command_stt._transcribe_audio, audio_data, small_job
            )

        self.command_stt.start_listening(
            callback=None,
            mode="command",
            on_speech_onset=on_speech_onset,
            on_utterance_flushed=_on_utterance_flushed,
        )

    def stop(self):
        self.wake_stt.stop()
        self.command_stt.stop()
        if self._tiny_stt:
            self._tiny_stt.stop()
