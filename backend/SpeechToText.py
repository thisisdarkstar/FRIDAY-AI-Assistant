"""
Real-time Speech-to-Text Transcription using Faster-Whisper

This module provides real-time audio transcription capabilities using the faster-whisper
library with continuous audio streaming and processing. It implements a multi-threaded
architecture to separate audio recording from transcription for optimal performance.
"""

from faster_whisper import WhisperModel
import sounddevice as sd
import numpy as np
import queue
import threading
import sys
import logging
import os
import warnings
warnings.filterwarnings("ignore", category=UserWarning, module="webrtcvad")
import webrtcvad
import collections
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

# Use a named logger that inherits from the root logger configured in main.py.
# Do NOT call basicConfig() here — main.py owns the root logger configuration.
logger = logging.getLogger(__name__)

class SpeechToText:
    def __init__(self, model_size="small", device="cuda", compute_type="float16"):
        self.model_size = model_size
        self.device = device
        self.compute_type = compute_type

        # Microphone device — read from MIC_DEVICE_INDEX in .env, or use OS default
        _mic_env = os.environ.get("MIC_DEVICE_INDEX", "").strip()
        self.mic_device = int(_mic_env) if _mic_env.lstrip("-").isdigit() else None
        if self.mic_device is not None:
            _dev_name = sd.query_devices(self.mic_device)["name"]
            logger.info(f"Microphone: [{self.mic_device}] {_dev_name}")
        else:
            logger.info("Microphone: OS default")

        # Audio Parameters
        self.samplerate = 16000
        self.block_duration = 0.03
        self.channels = 1
        
        # VAD Parameters
        self.vad_aggressiveness = 3
        self.silence_threshold_ms = 500
        self.min_recording_ms = 1000
        
        # Derived Constants
        self.frames_per_block = int(self.samplerate * self.block_duration)
        self.silence_threshold_frames = int(self.silence_threshold_ms / (self.block_duration * 1000))
        
        # State
        self.audio_queue = queue.Queue()
        self.transcription_active = False
        self.vad = webrtcvad.Vad(self.vad_aggressiveness)
        self.recorder_thread = None
        
        self._load_model()
        
    def _load_model(self):
        try:
            self.model = WhisperModel(self.model_size, device=self.device, compute_type=self.compute_type)
            logger.info(f"Successfully loaded Whisper model: {self.model_size} on {self.device}")
        except Exception as e:
            logger.warning(f"Failed to load Whisper model on '{self.device}': {e}")
            # Auto-fallback: if CUDA fails, retry on CPU
            if self.device != "cpu":
                logger.info("Retrying Whisper model load on CPU...")
                try:
                    self.device = "cpu"
                    self.compute_type = "int8"  # CPU-friendly
                    self.model = WhisperModel(self.model_size, device="cpu", compute_type="int8")
                    logger.info(f"Whisper model loaded on CPU (fallback).")
                    print(f"⚠️  CUDA not available for STT — fallen back to CPU.", flush=True)
                except Exception as e2:
                    logger.error(f"CPU fallback also failed: {e2}")
                    raise RuntimeError(f"Cannot load Whisper model: {e2}") from e2
            else:
                raise RuntimeError(f"Cannot load Whisper model: {e}") from e

    def _audio_callback(self, indata, frames, time, status):
        if status:
            logger.warning(f"Audio stream status: {status}")
        if self.transcription_active:
            try:
                self.audio_queue.put(indata.copy())
            except Exception as e:
                logger.error(f"Error putting audio data in queue: {e}")

    def _recorder(self):
        """Continuous audio recording thread."""
        try:
            with sd.InputStream(
                device=self.mic_device,
                samplerate=self.samplerate,
                channels=self.channels,
                callback=self._audio_callback,
                blocksize=self.frames_per_block
            ):
                logger.info("Audio recording started...")
                while self.transcription_active:
                    sd.sleep(100)
        except Exception as e:
            logger.error(f"Error in audio recorder: {e}")
            self.transcription_active = False

    def start_listening(self, callback=None):
        """
        Starts the transcription process.
        Args:
            callback (function): Function to call with transcribed text (str).
        """
        self.transcription_active = True
        
        # Start recorder thread
        self.recorder_thread = threading.Thread(target=self._recorder, daemon=True)
        self.recorder_thread.start()
        
        logger.info("Transcription started. Speak into your microphone...")
        
        # Buffering logic
        PRE_BUFFER_DURATION = 0.3 
        pre_buffer_size = int(PRE_BUFFER_DURATION / self.block_duration)
        pre_speech_buffer = collections.deque(maxlen=pre_buffer_size)
        
        current_speech_frames = []
        silence_counter = 0
        is_speaking = False
        
        try:
            while self.transcription_active:
                try:
                    block = self.audio_queue.get(timeout=0.1)
                    
                    # VAD Check
                    block_int16 = (np.clip(block, -1, 1) * 32767).astype(np.int16).tobytes()
                    is_speech_frame = False
                    try:
                        is_speech_frame = self.vad.is_speech(block_int16, self.samplerate)
                    except Exception:
                        pass

                    duration_ms = (len(current_speech_frames) * self.block_duration * 1000)
                    MAX_RECORDING_MS = 5000 # Force transcribe every 5 seconds to catch interruptions

                    if is_speech_frame:
                        if not is_speaking:
                            is_speaking = True
                            current_speech_frames.extend(pre_speech_buffer)
                            pre_speech_buffer.clear()
                        current_speech_frames.append(block)
                        silence_counter = 0
                        
                        # FORCE TRANSCRIBE if getting too long (Interruption check)
                        if duration_ms > MAX_RECORDING_MS:
                             is_speaking = False # Force reset
                             audio_data = np.concatenate(current_speech_frames).flatten().astype(np.float32)
                             self._transcribe_audio(audio_data, callback)
                             current_speech_frames = []
                             silence_counter = 0

                    else:
                        if is_speaking:
                            current_speech_frames.append(block)
                            silence_counter += 1
                            if silence_counter > self.silence_threshold_frames or duration_ms > MAX_RECORDING_MS:
                                is_speaking = False
                                if duration_ms > self.min_recording_ms / 2:
                                    audio_data = np.concatenate(current_speech_frames).flatten().astype(np.float32)
                                    self._transcribe_audio(audio_data, callback)
                                current_speech_frames = []
                                silence_counter = 0
                        else:
                            pre_speech_buffer.append(block)
                            
                except queue.Empty:
                    continue
                except Exception as e:
                    logger.error(f"Error in transcription loop: {e}")
                    
        except KeyboardInterrupt:
            logger.info("Transcription stopped by user.")
        finally:
            self.stop()

    def _transcribe_audio(self, audio_data, callback):
        try:
            segments, info = self.model.transcribe(
                audio_data, language="en", beam_size=1, condition_on_previous_text=False
            )
            for segment in segments:
                text = segment.text.strip()
                if text:
                    logger.info(f"Transcribed: {text}")
                    if callback:
                        callback(text)
        except Exception as e:
            logger.error(f"Whisper inference error: {e}")

    def stop(self):
        self.transcription_active = False
        if self.recorder_thread and self.recorder_thread.is_alive():
            self.recorder_thread.join(timeout=1.0)
        logger.info("SpeechToText stopped.")

if __name__ == "__main__":
    # Test Mode
    stt = SpeechToText()
    try:
        stt.start_listening(lambda text: print(f"Callback received: {text}"))
    except KeyboardInterrupt:
        stt.stop()