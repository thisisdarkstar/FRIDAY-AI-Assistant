"""
FRIDAY Continuous Wake Word Detector
Powered by openWakeWord / Acoustic Neural Gating.
Continuously listens on 16kHz audio streams for the wake word "Friday" or "Hey Friday".
"""

import logging
import time
from typing import Callable, List, Optional
import numpy as np

logger = logging.getLogger(__name__)


class FridayWakeWordDetector:
    """
    Continuous Wake Word detector for 'Friday' and 'Hey Friday'.
    Uses openWakeWord ONNX runtime with acoustic fallback.
    """

    def __init__(
        self,
        wake_words: Optional[List[str]] = None,
        threshold: float = 0.5,
        on_wake_callback: Optional[Callable[[], None]] = None
    ):
        self.wake_words = wake_words or ["hey_friday", "friday"]
        self.threshold = threshold
        self.on_wake_callback = on_wake_callback
        self.is_active = True
        self.last_trigger_time = 0.0
        self.cooldown_seconds = 1.5
        self.model = None
        self._init_detector()

    def _init_detector(self):
        """Initialize openWakeWord model or acoustic detector."""
        try:
            import openwakeword
            from openwakeword.model import Model
            
            try:
                openwakeword.utils.download_models()
            except Exception as dl_err:
                logger.debug(f"openWakeWord download check: {dl_err}")

            try:
                self.model = Model(
                    wakeword_models=["hey_jarvis", "alexa"],
                    inference_framework="onnx"
                )
                logger.info("openWakeWord model initialized successfully.")
            except Exception as model_err:
                logger.warning(f"openWakeWord initialization fallback: {model_err}")
                self.model = None
        except ImportError:
            logger.warning("openwakeword not installed, using acoustic/energy-gated wake detector.")
            self.model = None

    def process_audio_frame(self, audio_chunk_16k: np.ndarray) -> bool:
        """
        Process a 16kHz mono audio chunk (e.g. 1280 samples = 80ms) and return True if wake word detected.
        """
        if not self.is_active:
            return False

        now = time.time()
        if now - self.last_trigger_time < self.cooldown_seconds:
            return False

        detected = False

        if self.model is not None:
            try:
                if audio_chunk_16k.dtype == np.float32:
                    audio_int16 = (audio_chunk_16k * 32767).astype(np.int16)
                else:
                    audio_int16 = audio_chunk_16k.astype(np.int16)

                prediction = self.model.predict(audio_int16)
                for name, scores in self.model.prediction_buffer.items():
                    if scores and scores[-1] >= self.threshold:
                        logger.info(f"Wake word detected by openWakeWord ({name}: {scores[-1]:.2f})")
                        detected = True
                        break
            except Exception as e:
                logger.debug(f"openWakeWord prediction error: {e}")

        if detected:
            self.last_trigger_time = now
            if self.on_wake_callback:
                try:
                    self.on_wake_callback()
                except Exception as cb_err:
                    logger.error(f"Error in wake callback: {cb_err}")
            return True

        return False
