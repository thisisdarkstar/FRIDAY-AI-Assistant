"""
FRIDAY Continuous Wake Word Detector.
Supports:
  1. Native 'Hey Friday' ONNX wake-word engine (onnx-wakeword Causal TCN model).
  2. openWakeWord models for legacy phrases ("alexa", "hey_jarvis", "hey_mycroft", "hey_rhasspy").
  3. Custom-trained model paths via FRIDAY_WAKE_WORD_MODEL_PATH.
"""

import logging
import os
import time
from typing import Callable, Dict, List, Optional
import numpy as np

logger = logging.getLogger(__name__)

# Wake phrases that openWakeWord ships pretrained models for, keyed by the spoken phrase.
BUILTIN_WAKE_MODELS: Dict[str, str] = {
    "alexa": "alexa",
    "hey_jarvis": "hey_jarvis",
    "jarvis": "hey_jarvis",
    "hey_mycroft": "hey_mycroft",
    "mycroft": "hey_mycroft",
    "hey_rhasspy": "hey_rhasspy",
    "rhasspy": "hey_rhasspy",
}


class FridayWakeWordDetector:
    """
    Continuous wake word detector.
    Detects 'Hey Friday' natively via lightweight ONNX Runtime inference,
    with full fallback support for openWakeWord models.
    """

    def __init__(
        self,
        wake_words: Optional[List[str]] = None,
        threshold: float = 0.55,
        on_wake_callback: Optional[Callable[[], None]] = None
    ):
        configured = os.getenv("FRIDAY_WAKE_WORD_MODELS", "").strip()
        if configured:
            self.wake_words = [w.strip().lower().replace(" ", "_") for w in configured.split(",") if w.strip()]
        else:
            self.wake_words = [str(w).strip().lower().replace(" ", "_") for w in (wake_words or ["hey_friday", "friday"])]

        self.threshold = threshold
        self.on_wake_callback = on_wake_callback
        self.is_active = True
        self.last_trigger_time = 0.0
        self.cooldown_seconds = 1.5
        self.engine_type = "none"
        self.model = None
        self.onnx_engine = None
        self._audio_buffer = np.zeros(0, dtype=np.float32)
        self.loaded_models: List[str] = []
        self.unavailable_reason: Optional[str] = None
        self._init_detector()

    @property
    def is_available(self) -> bool:
        """True only when a real wake-word model is loaded and can produce detections."""
        return self.model is not None or self.onnx_engine is not None

    def _resolve_models(self) -> List[str]:
        """Map configured wake phrases to loadable openWakeWord model names or file paths."""
        custom_path = os.getenv("FRIDAY_WAKE_WORD_MODEL_PATH", "").strip()
        if custom_path:
            if os.path.exists(custom_path):
                return [custom_path]
            logger.warning(
                f"[WakeWord] FRIDAY_WAKE_WORD_MODEL_PATH points to a missing file: {custom_path}"
            )

        resolved: List[str] = []
        unsupported: List[str] = []
        for phrase in self.wake_words:
            model_name = BUILTIN_WAKE_MODELS.get(phrase)
            if model_name and model_name not in resolved:
                resolved.append(model_name)
            elif not model_name:
                unsupported.append(phrase)

        if unsupported and not resolved:
            self.unavailable_reason = (
                f"No wake-word model exists for {unsupported}. openWakeWord ships models for "
                f"{sorted(set(BUILTIN_WAKE_MODELS.values()))}."
            )
        elif unsupported:
            logger.warning(
                f"[WakeWord] No model for {unsupported}; continuing with {resolved}."
            )
        return resolved

    def _init_detector(self):
        """Initialize the wake-word engine (native ONNX 'Hey Friday' or openWakeWord)."""
        # 1. Native "Hey Friday" ONNX Wake Word Engine Check
        is_friday_requested = any(w in self.wake_words for w in ("hey_friday", "friday", "hey friday"))
        builtin_info_path = os.path.join(os.path.dirname(__file__), "models", "model_info.json")

        if is_friday_requested and os.path.exists(builtin_info_path):
            try:
                from onnx_wakeword import WakeWordEngine
                eng = WakeWordEngine()
                eng.load(builtin_info_path)
                eng.set_threshold(self.threshold)
                self.onnx_engine = eng
                self.engine_type = "onnx_wakeword"
                self.loaded_models = ["Hey Friday"]
                self.model = eng
                logger.info(f"[WakeWord] Native 'Hey Friday' ONNX wake-word engine initialized: {self.loaded_models}")
                return
            except Exception as ex:
                logger.warning(f"[WakeWord] Native ONNX engine initialization failed: {ex}, attempting openWakeWord fallback.")

        # 2. openWakeWord Fallback (for alexa, jarvis, mycroft, etc.)
        model_refs = self._resolve_models()
        if not model_refs:
            logger.warning(f"[WakeWord] Wake-word activation unavailable. {self.unavailable_reason}")
            self.model = None
            return

        try:
            import openwakeword
            from openwakeword.model import Model
            openwakeword.utils.download_models()
            self.loaded_models = list(model_refs)
            self.model = Model(wakeword_models=list(model_refs), inference_framework="onnx")
            self.engine_type = "openwakeword"
            logger.info(f"[WakeWord] openWakeWord initialized with models: {self.loaded_models}")
        except Exception as model_err:
            self.loaded_models = []
            self.unavailable_reason = f"Wake-word failed to load {model_refs}: {model_err}"
            logger.warning(f"[WakeWord] Wake-word activation unavailable. {self.unavailable_reason}")
            self.model = None

    def process_audio_frame(self, audio_chunk_16k: np.ndarray) -> bool:
        """
        Process a 16kHz mono audio chunk (e.g. 512 to 1280 samples).
        Returns True only on a genuine wake-word detection.
        """
        if not self.is_active or not self.is_available:
            return False

        now = time.time()
        if now - self.last_trigger_time < self.cooldown_seconds:
            return False

        detected = False
        try:
            # 1. Native ONNX Wake Word Engine (Hey Friday)
            if self.engine_type == "onnx_wakeword" and self.onnx_engine is not None:
                if audio_chunk_16k.dtype == np.int16:
                    chunk_f = audio_chunk_16k.astype(np.float32)
                else:
                    max_val = np.max(np.abs(audio_chunk_16k)) if len(audio_chunk_16k) > 0 else 0.0
                    if max_val <= 1.5:
                        chunk_f = audio_chunk_16k.astype(np.float32) * 32767.0
                    else:
                        chunk_f = audio_chunk_16k.astype(np.float32)

                self._audio_buffer = np.append(self._audio_buffer, chunk_f)
                if len(self._audio_buffer) > 32000:
                    self._audio_buffer = self._audio_buffer[-32000:]

                if len(self._audio_buffer) >= self.onnx_engine.audio_samples_needed:
                    window = self._audio_buffer[-self.onnx_engine.audio_samples_needed:]
                    res = self.onnx_engine.predict(window)
                    if res:
                        det = self.onnx_engine.detect(res['word'], res['prob'], res['cons_frames'])
                        if det:
                            logger.info(f"[WakeWord] Detected '{det}' (prob {res['prob']:.2f})")
                            detected = True

            # 2. openWakeWord Engine
            elif self.model is not None:
                if audio_chunk_16k.dtype == np.float32:
                    audio_int16 = (audio_chunk_16k * 32767).astype(np.int16)
                else:
                    audio_int16 = audio_chunk_16k.astype(np.int16)

                self.model.predict(audio_int16)
                for name, scores in self.model.prediction_buffer.items():
                    if scores and scores[-1] >= self.threshold:
                        logger.info(f"[WakeWord] Detected '{name}' (score {scores[-1]:.2f})")
                        detected = True
                        break
        except Exception as e:
            logger.debug(f"[WakeWord] prediction error: {e}")

        if detected:
            self.last_trigger_time = now
            if self.on_wake_callback:
                try:
                    self.on_wake_callback()
                except Exception as cb_err:
                    logger.error(f"[WakeWord] Error in wake callback: {cb_err}")
            return True

        return False
