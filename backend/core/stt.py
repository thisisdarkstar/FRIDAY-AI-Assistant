"""
Speech to Text Module using Faster-Whisper

Provides real-time audio transcription with VAD (Voice Activity Detection).
"""

from faster_whisper import WhisperModel
import sounddevice as sd
import numpy as np
import queue
import threading
import logging
import os
import warnings

warnings.filterwarnings("ignore", category=UserWarning, module="webrtcvad")
import webrtcvad

logger = logging.getLogger(__name__)


class SpeechToText:
    def __init__(self, model_size: str = "small", device: str = "cuda", compute_type: str = "float16"):
        self.model_size = model_size
        self.device = device
        self.compute_type = compute_type

        mic_env = os.environ.get("MIC_DEVICE_INDEX", "").strip()
        self.mic_device = int(mic_env) if mic_env.lstrip("-").isdigit() else None
        
        self.samplerate = 16000
        self.block_duration = 0.03
        self.channels = 1
        
        self.vad_aggressiveness = 2  # More strict VAD
        self.silence_threshold_ms = 2000  # 2 seconds silence to trigger
        self.min_recording_ms = 800  # Minimum recording time (0.8 seconds)
        
        self.frames_per_block = int(self.samplerate * self.block_duration)
        self.silence_threshold_frames = int(self.silence_threshold_ms / (self.block_duration * 1000))
        
        self.audio_queue = queue.Queue()
        self.transcription_active = False
        self.vad = webrtcvad.Vad(self.vad_aggressiveness)
        self.recorder_thread = None
        
        self._load_model()
        
    def _load_model(self):
        try:
            self.model = WhisperModel(self.model_size, device=self.device, compute_type=self.compute_type)
            logger.info(f"Loaded Whisper: {self.model_size} on {self.device}")
        except Exception as e:
            logger.warning(f"GPU failed, falling back to CPU: {e}")
            if self.device != "cpu":
                self.device = "cpu"
                self.compute_type = "int8"
                self.model = WhisperModel(self.model_size, device="cpu", compute_type="int8")

    def _audio_callback(self, indata, frames, time, status):
        if status:
            logger.warning(f"Audio status: {status}")
        if self.transcription_active:
            try:
                self.audio_queue.put(indata.copy())
            except Exception as e:
                logger.error(f"Audio queue error: {e}")

    def _recorder(self):
        try:
            with sd.InputStream(
                device=self.mic_device,
                samplerate=self.samplerate,
                channels=self.channels,
                callback=self._audio_callback,
                blocksize=self.frames_per_block
            ):
                logger.info("Recording started...")
                while self.transcription_active:
                    sd.sleep(100)
        except Exception as e:
            logger.error(f"Recorder error: {e}")
            self.transcription_active = False

    def start_listening(self, callback=None):
        """Start continuous transcription."""
        self.transcription_active = True
        
        self.recorder_thread = threading.Thread(target=self._recorder, daemon=True)
        self.recorder_thread.start()
        
        logger.info("Listening for speech...")
        audio_buffer = []
        silence_frames = 0
        
        try:
            while self.transcription_active:
                try:
                    block = self.audio_queue.get(timeout=0.1)
                    audio_buffer.append(block)
                    
                    # Check if block has audio (not silent)
                    if np.abs(block).mean() > 0.01:
                        silence_frames = 0
                    else:
                        silence_frames += 1
                    
                    # Transcribe after enough audio OR after long silence
                    # Use configurable thresholds: ~2s silence or ~0.8s min audio
                    min_audio_blocks = int(self.min_recording_ms / (self.block_duration * 1000))
                    if len(audio_buffer) >= min_audio_blocks * 3 or (silence_frames > self.silence_threshold_frames and len(audio_buffer) >= min_audio_blocks):
                        audio_data = np.concatenate(audio_buffer).flatten().astype(np.float32)
                        self._transcribe_audio(audio_data, callback)
                        audio_buffer = []
                        silence_frames = 0
                        
                except queue.Empty:
                    continue
                    
        except KeyboardInterrupt:
            logger.info("Stopped by user.")
        finally:
            if audio_buffer:
                audio_data = np.concatenate(audio_buffer).flatten().astype(np.float32)
                self._transcribe_audio(audio_data, callback)
            self.stop()

    def _transcribe_audio(self, audio_data, callback):
        try:
            segments, info = self.model.transcribe(
                audio_data, language="en", beam_size=5, condition_on_previous_text=False
            )
            texts = []
            confidence = getattr(info, 'probability', 1.0) if info else 1.0
            
            for segment in segments:
                text = segment.text.strip()
                if text:
                    texts.append(text)
            
            if texts:
                result = " ".join(texts)
                
                if len(result) < 3:
                    return
                
                clean_result = result.lower().strip()
                
                # Fix common transcription errors (post-processing)
                corrections = {
                    "screen slot": "screenshot",
                    "screen sort": "screenshot",
                    "screen shot": "screenshot",
                    "screen snap": "screenshot",
                    "screen saap": "screenshot",
                    "screen salt": "screenshot",
                    "screen soot": "screenshot",
                    "skreen shot": "screenshot",
                    "scare shot": "screenshot",
                    "skrip": "screenshot",
                    "scrap": "screenshot",
                    "snap": "screenshot",
                    "snip": "screenshot",
                    # Thank you variations (Indian English)
                    "tank you": "thank you",
                    "tanks you": "thank you",
                    "thank u": "thank you",
                    "thanks u": "thank you",
                    "thanq you": "thank you",
                    "thnx": "thanks",
                    "thx": "thanks",
                    "tq": "thank you",
                    # Common Indian English / misheard
                    "premise": "premium",
                    "close the edges": "close edge",
                    "close the edge": "close edge",
                    "close microsoft edge": "close edge",
                    "close ms edge": "close edge",
                    # App name variations (Indian English)
                    "whats up": "whatsapp",
                    "whatsup": "whatsapp",
                    "watsapp": "whatsapp",
                    "wats up": "whatsapp",
                    "face book": "facebook",
                    "faces book": "facebook",
                    "open what's up": "open whatsapp",
                    # Browser commands
                    "close the page": "close the tab",
                    "close page": "close tab",
                    # Exit/quit to close
                    "exit ": "close ",
                    "quit ": "close ",
                    # Email corrections
                    "check my emails": "check my emails",
                    "check my email": "check my emails",
                    "check emails": "check my emails",
                    "check e-mail": "check my emails",
                    "emails": "emails",
                }
                for wrong, correct in corrections.items():
                    if wrong in clean_result:
                        clean_result = clean_result.replace(wrong, correct)
                        result = result.replace(wrong, correct)
                        logger.info(f"Corrected '{wrong}' to '{correct}'")
                
                # Filter common false positives
                false_positives = ["you", "yeah", "yep", "nope", "okay", "ok", "uh", "um", "ah", "oh", "thank", "thanks", "sorry", "please", "hey", "welcome", "ya", "yup", "nope", "k", "kk", "hmm", "huh", "huhu", "whats up", "what's up", "hi", "hello", "good morning", "good evening", "good night"]
                if clean_result in false_positives:
                    logger.info(f"Ignoring false positive: {result}")
                    return
                
                # Ignore phrases that are just greetings/thanks/acknowledgments
                greeting_thanks = [
                    "thank you", "thanks you", "thank u", "thanks a lot", "thank you very much",
                    "you're welcome", "welcome", "no problem", "it's okay", "sure", "yeah", "yep", "nope",
                    "ok", "okay", "alright", "got it", "understood", "i see"
                ]
                if clean_result in greeting_thanks:
                    logger.info(f"Ignoring greeting/thanks: {result}")
                    return
                
                # Ignore single word that's not an action (but screenshot IS an action)
                if len(clean_result.split()) == 1 and not any(w in clean_result for w in ["open", "close", "stop", "delete", "screenshot"]):
                    logger.info(f"Ignoring single word: {result}")
                    return
                
                if clean_result.startswith("you ") and len(clean_result.split()) < 4:
                    logger.info(f"Ignoring false positive: {result}")
                    return
                
                # Ignore very short transcriptions that are likely noise
                if len(clean_result) < 3:
                    logger.info(f"Ignoring too short: {result}")
                    return
                
                # Higher confidence threshold to reduce false triggers
                if confidence and confidence < 0.6:
                    logger.info(f"Ignoring low confidence: {result} ({confidence:.2f})")
                    return
                
                logger.info(f"Transcribed: {result} ({confidence:.2f})")
                if callback:
                    callback(result, confidence)
                    
        except Exception as e:
            logger.error(f"Transcription error: {e}")

    def stop(self):
        self.transcription_active = False
        if self.recorder_thread and self.recorder_thread.is_alive():
            self.recorder_thread.join(timeout=1.0)
        logger.info("STT stopped.")


if __name__ == "__main__":
    stt = SpeechToText(model_size="small")
    try:
        stt.start_listening(lambda text, conf: print(f"You: {text} (conf: {conf:.2f})"))
    except KeyboardInterrupt:
        stt.stop()
