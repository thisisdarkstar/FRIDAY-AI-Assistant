"""
FRIDAY Voice Pipeline - Modern Voice Activity Detection (VAD) using Silero VAD v5
"""

import logging
import numpy as np
from typing import Optional, Callable

logger = logging.getLogger(__name__)


class SileroVoiceDetector:
    """Real-time Voice Activity Detector powered by Silero VAD."""

    def __init__(self, sample_rate: int = 16000, threshold: float = 0.5):
        self.sample_rate = sample_rate
        self.threshold = threshold
        self.model = None
        self._is_speaking = False
        self._phrase_buffer = []
        self._silence_chunks = 0
        self._has_speech = False
        self._init_model()

    def _init_model(self) -> None:
        try:
            import silero_vad
            self.model = silero_vad.load_silero_vad()
            logger.info("Silero VAD v5 loaded successfully")
        except Exception as e:
            logger.warning(f"Could not load Silero VAD model ({e}), falling back to energy detector.")
            self.model = None

    def reset_states(self) -> None:
        """Reset recurrent states and phrase buffers."""
        if self.model and hasattr(self.model, "reset_states"):
            try:
                self.model.reset_states()
            except Exception:
                pass
        self._is_speaking = False
        self._phrase_buffer = []
        self._silence_chunks = 0
        self._has_speech = False

    def is_speech_chunk(self, audio_chunk: np.ndarray) -> bool:
        """Alias for process_chunk to check if an audio chunk has active voice."""
        return self.process_chunk(audio_chunk)

    def feed_audio_chunk(self, audio_chunk: np.ndarray) -> Optional[np.ndarray]:
        """
        Buffer continuous audio frames. Returns the concatenated phrase numpy array
        when speech followed by ~0.45s of silence is detected.
        """
        is_speech = self.process_chunk(audio_chunk)
        
        if is_speech:
            self._has_speech = True
            self._silence_chunks = 0
            self._phrase_buffer.append(audio_chunk)
        elif self._has_speech:
            self._silence_chunks += 1
            self._phrase_buffer.append(audio_chunk)
            
            # ~0.45 seconds of silence after speech (approx 14 chunks of 32ms)
            if self._silence_chunks >= 14:
                if len(self._phrase_buffer) >= 10: # At least ~0.3s of total speech
                    # Trim off trailing silence chunks so Whisper only transcribes genuine speech
                    trimmed = self._phrase_buffer[:-8] if len(self._phrase_buffer) > 10 else self._phrase_buffer
                    phrase = np.concatenate(trimmed)
                    self.reset_states()
                    return phrase
                else:
                    self.reset_states()
                    return None

        return None

    def process_chunk(self, audio_chunk: np.ndarray, on_speech_onset: Optional[Callable[[], None]] = None) -> bool:
        """
        Process a 16kHz PCM audio chunk (e.g. 512 samples / 32ms).
        Returns True if speech is actively detected.
        Triggers on_speech_onset callback on the rising edge (transition from silence -> speech).
        """
        if self.model is None:
            # Fallback RMS energy detector
            rms = np.sqrt(np.mean(audio_chunk.astype(np.float32) ** 2))
            is_speech = rms > 300.0
        else:
            try:
                import torch
                # Convert numpy float32 / int16 to torch float32 tensor normalized [-1.0, 1.0]
                if audio_chunk.dtype == np.int16:
                    tensor = torch.from_numpy(audio_chunk.astype(np.float32) / 32768.0)
                else:
                    tensor = torch.from_numpy(audio_chunk.astype(np.float32))

                if tensor.ndim == 1:
                    tensor = tensor.unsqueeze(0)

                speech_prob = self.model(tensor, self.sample_rate).item()
                is_speech = speech_prob >= self.threshold
            except Exception as e:
                logger.debug(f"Silero VAD chunk inference error: {e}")
                is_speech = False

        # Check for onset transition (silence -> speech)
        if is_speech and not self._is_speaking:
            self._is_speaking = True
            if on_speech_onset:
                try:
                    on_speech_onset()
                except Exception as e:
                    logger.debug(f"Error in on_speech_onset callback: {e}")
        elif not is_speech:
            self._is_speaking = False

        return is_speech
