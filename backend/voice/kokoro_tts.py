"""
FRIDAY Offline Neural Text-to-Speech Engine
Powered by Kokoro-82M ONNX Runtime with Edge-TTS Fallback & Instant Barge-In Cancellation.
"""

import asyncio
import logging
import os
from pathlib import Path
from typing import Optional, Tuple
import numpy as np

logger = logging.getLogger(__name__)


class KokoroTTSEngine:
    """
    Studio-quality 100% offline neural TTS using Kokoro-82M.
    Supports instant Barge-In playback interruption via sounddevice.
    """

    def __init__(
        self,
        model_path: Optional[str] = None,
        voices_path: Optional[str] = None,
        default_voice: str = "am_adam",
        speed: float = 1.05
    ):
        self.model_path = model_path or "data/models/kokoro-v0_19.onnx"
        self.voices_path = voices_path or "data/models/voices.bin"
        self.default_voice = default_voice
        self.speed = speed
        self.is_speaking = False
        self.kokoro = None
        self._init_kokoro()

    def _init_kokoro(self):
        """Initialize Kokoro ONNX model if weights exist."""
        try:
            from kokoro_onnx import Kokoro
            if os.path.exists(self.model_path) and os.path.exists(self.voices_path):
                self.kokoro = Kokoro(self.model_path, self.voices_path)
                logger.info(f"Kokoro-82M TTS engine initialized from {self.model_path}")
            else:
                logger.info(
                    f"Kokoro-82M ONNX weights not found at '{self.model_path}'. "
                    "Operating with high-speed Edge-TTS fallback."
                )
                self.kokoro = None
        except Exception as e:
            logger.warning(f"Kokoro initialization warning: {e}. Using Edge-TTS fallback.")
            self.kokoro = None

    async def synthesize(self, text: str, voice: Optional[str] = None) -> Tuple[Optional[np.ndarray], int]:
        """
        Synthesize text to raw audio samples (float32 array) and sample rate.
        """
        voice_id = voice or self.default_voice

        # 1. Try local Kokoro-82M
        if self.kokoro is not None:
            try:
                loop = asyncio.get_running_loop()
                samples, sample_rate = await loop.run_in_executor(
                    None,
                    lambda: self.kokoro.create(text, voice=voice_id, speed=self.speed)
                )
                return samples, sample_rate
            except Exception as e:
                logger.warning(f"Kokoro synthesis failed: {e}. Falling back to Edge-TTS.")

        # 2. Fallback to Edge-TTS
        try:
            import edge_tts
            import io
            import soundfile as sf
            
            communicate = edge_tts.Communicate(text, "en-US-AriaNeural")
            audio_data = b""
            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    audio_data += chunk["data"]
                    
            if audio_data:
                # Decode to float32 numpy array
                with io.BytesIO(audio_data) as f:
                    samples, sample_rate = sf.read(f, dtype="float32")
                return samples, sample_rate
        except Exception as e:
            logger.error(f"Edge-TTS fallback error: {e}")

        return None, 24000

    async def speak_async(self, text: str, voice: Optional[str] = None) -> bool:
        """Synthesize and play speech asynchronously without blocking the event loop."""
        try:
            import sounddevice as sd
            samples, sample_rate = await self.synthesize(text, voice)
            if samples is not None and len(samples) > 0:
                self.is_speaking = True
                sd.play(samples, sample_rate)
                # Wait for playback completion while checking is_speaking for barge-in
                duration = len(samples) / float(sample_rate)
                steps = int(duration / 0.05)
                for _ in range(steps):
                    if not self.is_speaking:
                        sd.stop()
                        break
                    await asyncio.sleep(0.05)
                sd.stop()
                self.is_speaking = False
                return True
        except Exception as e:
            logger.error(f"Error in speak_async: {e}")
            self.is_speaking = False
        return False

    def speak_sync(self, text: str, voice: Optional[str] = None) -> bool:
        """Synthesize and play speech synchronously with Barge-In capability."""
        try:
            import sounddevice as sd
            self.is_speaking = True
            
            # Check if there is already an event loop
            try:
                loop = asyncio.get_event_loop()
                if loop.is_running():
                    # Run in background task
                    asyncio.create_task(self.speak_async(text, voice))
                    return True
            except RuntimeError:
                pass

            loop = asyncio.new_event_loop()
            samples, sample_rate = loop.run_until_complete(self.synthesize(text, voice))
            loop.close()

            if samples is not None and len(samples) > 0:
                sd.play(samples, sample_rate)
                sd.wait()
                self.is_speaking = False
                return True
        except Exception as e:
            logger.error(f"Error in speak_sync: {e}")
            self.is_speaking = False
        return False

    def interrupt(self):
        """Instantly terminates active audio playback on Barge-In."""
        try:
            import sounddevice as sd
            sd.stop()
            self.is_speaking = False
            logger.info("Barge-In triggered: TTS audio playback interrupted instantly.")
        except Exception as e:
            logger.debug(f"Error interrupting TTS: {e}")


# Global instance
kokoro_tts = KokoroTTSEngine()
