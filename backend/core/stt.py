"""
Speech to text using faster-whisper with low-latency frame VAD.
"""

from __future__ import annotations

from collections import deque
from concurrent.futures import ThreadPoolExecutor
import logging
import os
import queue
import threading
import warnings

from faster_whisper import WhisperModel
import numpy as np
import sounddevice as sd

warnings.filterwarnings("ignore", category=UserWarning, module="webrtcvad")
import webrtcvad

from backend.utils.voice_normalization import analyze_transcript

logger = logging.getLogger(__name__)

_RMS_TARGET = 0.1    # target RMS level (~-20 dBFS)
_RMS_MAX_GAIN = 10.0  # cap to avoid over-amplifying near-silence
_ENERGY_GATE = 0.002  # RMS below this → treat as silence without calling webrtcvad


class SpeechToText:
    MODE_CONFIGS = {
        "wake": {
            "vad_aggressiveness": 1,
            "silence_threshold_ms": 300,
            "min_recording_ms": 180,
            "max_recording_ms": 1800,
            "pre_roll_frames": 3,
            "beam_size": 1,
            "confidence_threshold": 0.35,
            "word_timestamps": False,
        },
        "command": {
            "vad_aggressiveness": 2,
            "silence_threshold_ms": 700,
            "min_recording_ms": 350,
            "max_recording_ms": 5000,
            "pre_roll_frames": 5,
            "beam_size": 3,
            "confidence_threshold": 0.45,
            "word_timestamps": False,
        },
    }

    def __init__(
        self,
        model_size: str | None = None,
        device: str | None = None,
        compute_type: str | None = None,
        mode: str = "command",
        language: str = "en",
    ):
        self.model_size = model_size or os.getenv("STT_MODEL_SIZE", "base")
        self.device = device or os.getenv("STT_DEVICE", "cpu")
        self.compute_type = compute_type or os.getenv("STT_COMPUTE_TYPE", "int8")
        self.language = language
        self.mode = "command"

        mic_env = os.environ.get("MIC_DEVICE_INDEX", "").strip()
        self.mic_device = int(mic_env) if mic_env.lstrip("-").isdigit() else None

        self.samplerate = 16000
        self.block_duration = 0.03
        self.channels = 1
        self.frames_per_block = int(self.samplerate * self.block_duration)

        self.audio_queue: queue.Queue[np.ndarray] = queue.Queue(maxsize=128)
        self.transcription_active = False
        self.recorder_thread: threading.Thread | None = None
        self._stop_event = threading.Event()
        self._session_lock = threading.Lock()
        self._session_token = 0

        # Single-worker executor: inference is submitted here so the listen loop
        # stays responsive while Whisper runs on the previous utterance.
        # max_workers=1 because WhisperModel is not safe for concurrent inference.
        self._transcription_executor = ThreadPoolExecutor(
            max_workers=1, thread_name_prefix="STT-Transcribe"
        )

        self._load_model()
        self.set_mode(mode)

    def set_mode(self, mode: str):
        mode = (mode or "command").lower()
        config = self.MODE_CONFIGS.get(mode, self.MODE_CONFIGS["command"])
        self.mode = mode
        self.vad_aggressiveness = config["vad_aggressiveness"]
        self.silence_threshold_ms = config["silence_threshold_ms"]
        self.min_recording_ms = config["min_recording_ms"]
        self.max_recording_ms = config["max_recording_ms"]
        self.pre_roll_frames = config["pre_roll_frames"]
        self.beam_size = config["beam_size"]
        self.confidence_threshold = config["confidence_threshold"]
        self.word_timestamps = config["word_timestamps"]
        self.vad = webrtcvad.Vad(self.vad_aggressiveness)
        self.silence_threshold_frames = max(1, int(self.silence_threshold_ms / (self.block_duration * 1000)))
        self.min_speech_frames = max(1, int(self.min_recording_ms / (self.block_duration * 1000)))
        self.max_recording_frames = max(self.min_speech_frames, int(self.max_recording_ms / (self.block_duration * 1000)))

    def _load_model(self):
        try:
            self.model = WhisperModel(self.model_size, device=self.device, compute_type=self.compute_type)
            logger.info("Loaded Whisper model=%s device=%s compute_type=%s", self.model_size, self.device, self.compute_type)
        except Exception as exc:
            logger.warning("Whisper load failed on %s/%s, falling back to CPU int8: %s", self.device, self.compute_type, exc)
            self.device = "cpu"
            self.compute_type = "int8"
            self.model = WhisperModel(self.model_size, device="cpu", compute_type="int8")

    def _advance_session_token(self) -> int:
        with self._session_lock:
            self._session_token += 1
            return self._session_token

    def _current_session_token(self) -> int:
        with self._session_lock:
            return self._session_token

    def _reset_runtime_state(self):
        self._stop_event.clear()
        while not self.audio_queue.empty():
            try:
                self.audio_queue.get_nowait()
            except queue.Empty:
                break

    def _audio_callback(self, indata, frames, time_info, status):
        if status:
            logger.warning("Audio status: %s", status)
        if not self.transcription_active:
            return
        try:
            self.audio_queue.put_nowait(indata.copy())
        except queue.Full:
            try:
                self.audio_queue.get_nowait()
            except queue.Empty:
                pass
            try:
                self.audio_queue.put_nowait(indata.copy())
            except queue.Full:
                logger.debug("Dropping audio block because queue is saturated")

    def _recorder(self):
        try:
            with sd.InputStream(
                device=self.mic_device,
                samplerate=self.samplerate,
                channels=self.channels,
                callback=self._audio_callback,
                blocksize=self.frames_per_block,
                dtype="float32",
            ):
                logger.info("Recording started in %s mode", self.mode)
                while self.transcription_active and not self._stop_event.is_set():
                    sd.sleep(50)
        except Exception as exc:
            logger.error("Recorder error: %s", exc)
            self.transcription_active = False
            self._stop_event.set()

    def _float_block_to_pcm(self, block: np.ndarray) -> bytes:
        clipped = np.clip(block.flatten(), -1.0, 1.0)
        pcm = (clipped * 32767.0).astype(np.int16)
        return pcm.tobytes()

    def _is_speech_block(self, block: np.ndarray) -> bool:
        # Fast energy gate: skip VAD entirely for very quiet blocks.
        # webrtcvad can return false positives on low-amplitude noise; this
        # filters ~80% of silent frames before they reach the VAD.
        if float(np.sqrt(np.mean(block ** 2))) < _ENERGY_GATE:
            return False
        try:
            return self.vad.is_speech(self._float_block_to_pcm(block), self.samplerate)
        except Exception as exc:
            logger.debug("VAD failure: %s", exc)
            return False

    @staticmethod
    def _normalize_audio(audio: np.ndarray) -> np.ndarray:
        """RMS-normalize to a consistent amplitude before Whisper inference."""
        rms = float(np.sqrt(np.mean(audio ** 2)))
        if rms < 1e-6:
            return audio  # near-silence — don't amplify noise floor
        gain = min(_RMS_TARGET / rms, _RMS_MAX_GAIN)
        return np.clip(audio * gain, -1.0, 1.0)

    def _build_transcription_job(self, callback, session_token: int) -> dict:
        return {
            "session_token": session_token,
            "mode": self.mode,
            "language": self.language,
            "beam_size": self.beam_size,
            "confidence_threshold": self.confidence_threshold,
            "word_timestamps": self.word_timestamps,
            "sensitivity": int(os.getenv("VOICE_WAKE_SENSITIVITY", "6")),
            "callback": callback,
            "error_callback": getattr(callback, 'on_error', None) if callback else None,
        }

    def start_listening(self, callback=None, mode: str | None = None, on_speech_onset=None):
        """Start listening until stop() is called.

        Args:
            callback: Called with (transcript, confidence) after each recognised utterance.
            mode: Optional STT mode override ("wake" or "command").
            on_speech_onset: Optional zero-argument callable fired immediately when the
                             VAD detects the *start* of a speech segment — before Whisper
                             transcription.  Use this to trigger barge-in TTS interruption
                             without waiting for a full transcription round-trip.
        """
        if mode:
            self.set_mode(mode)

        self.stop()
        self._reset_runtime_state()
        session_token = self._advance_session_token()
        self.transcription_active = True

        self.recorder_thread = threading.Thread(
            target=self._recorder, daemon=True, name=f"STT-Recorder-{self.mode}"
        )
        self.recorder_thread.start()

        logger.info("Listening for speech in %s mode...", self.mode)
        pre_roll: deque[np.ndarray] = deque(maxlen=self.pre_roll_frames)
        utterance_frames: list[np.ndarray] = []
        in_utterance = False
        speech_frames = 0
        silence_frames = 0

        try:
            while self.transcription_active and not self._stop_event.is_set():
                try:
                    block = self.audio_queue.get(timeout=0.1)
                except queue.Empty:
                    continue

                pre_roll.append(block)
                is_speech = self._is_speech_block(block)

                if is_speech:
                    if not in_utterance:
                        utterance_frames = list(pre_roll)
                        in_utterance = True
                        speech_frames = 1
                        # ── Barge-in hook ───────────────────────────────────────
                        # Fire immediately on utterance onset so the caller can stop
                        # TTS *before* waiting for a full Whisper round-trip.
                        if on_speech_onset is not None:
                            try:
                                on_speech_onset()
                            except Exception as _onset_exc:
                                logger.debug("on_speech_onset error: %s", _onset_exc)
                        # ────────────────────────────────────────────────────────
                    else:
                        utterance_frames.append(block)
                        speech_frames += 1
                    silence_frames = 0
                elif in_utterance:
                    utterance_frames.append(block)
                    silence_frames += 1

                should_flush = (
                    in_utterance
                    and speech_frames >= self.min_speech_frames
                    and (
                        silence_frames >= self.silence_threshold_frames
                        or len(utterance_frames) >= self.max_recording_frames
                    )
                )

                if should_flush:
                    audio_data = np.concatenate(utterance_frames).flatten().astype(np.float32)
                    job = self._build_transcription_job(callback, session_token)
                    # Submit inference to background thread; the listen loop continues
                    # capturing the next utterance immediately instead of blocking.
                    self._transcription_executor.submit(self._transcribe_audio, audio_data, job)
                    pre_roll.clear()
                    utterance_frames = []
                    in_utterance = False
                    speech_frames = 0
                    silence_frames = 0

        except KeyboardInterrupt:
            logger.info("Stopped by user.")
        finally:
            if utterance_frames and speech_frames >= self.min_speech_frames:
                audio_data = np.concatenate(utterance_frames).flatten().astype(np.float32)
                job = self._build_transcription_job(callback, session_token)
                self._transcription_executor.submit(self._transcribe_audio, audio_data, job)
            self.stop()

    def _estimate_confidence(self, segments, info) -> float:
        segment_scores = []
        for segment in segments:
            avg_logprob = getattr(segment, "avg_logprob", None)
            if avg_logprob is not None:
                segment_scores.append(float(np.exp(avg_logprob)))

        if segment_scores:
            return max(0.0, min(1.0, float(np.mean(segment_scores))))

        language_probability = getattr(info, "language_probability", None)
        if language_probability is not None:
            return max(0.0, min(1.0, float(language_probability)))

        return 1.0

    def _transcribe_audio(self, audio_data: np.ndarray, job: dict):
        session_token = job["session_token"]
        if session_token != self._current_session_token():
            logger.debug("Skipping stale transcription job before inference")
            return

        try:
            audio_data = self._normalize_audio(audio_data)
            segments_iter, info = self.model.transcribe(
                audio_data,
                language=job["language"],
                beam_size=job["beam_size"],
                condition_on_previous_text=False,
                vad_filter=False,       # webrtcvad already segmented speech; double-VAD wastes time
                word_timestamps=job["word_timestamps"],
            )
            segments = list(segments_iter)
            if session_token != self._current_session_token():
                logger.debug("Skipping stale transcription job after inference")
                return
            texts = [segment.text.strip() for segment in segments if segment.text and segment.text.strip()]
            if not texts:
                return

            raw_result = " ".join(texts)
            confidence = self._estimate_confidence(segments, info)
            analysis = analyze_transcript(raw_result, mode=job["mode"], sensitivity=job["sensitivity"])

            if analysis.should_ignore:
                logger.info("Ignoring %s transcript (%s): %s", job["mode"], analysis.ignore_reason, analysis.raw_text)
                return

            if confidence < job["confidence_threshold"]:
                logger.info("Ignoring low-confidence %s transcript: %s (%.2f)", job["mode"], analysis.normalized_text, confidence)
                return

            logger.info("Transcribed [%s]: %s (%.2f)", job["mode"], analysis.normalized_text, confidence)
            callback = job["callback"]
            error_callback = job.get("error_callback")
            if callback and session_token == self._current_session_token():
                callback(analysis.normalized_text, confidence)
        except Exception as exc:
            logger.error("Transcription error: %s", exc)
            # Notify caller of transcription failure
            error_callback = job.get("error_callback")
            if error_callback:
                try:
                    error_callback(f"STT_ERROR: {exc}")
                except Exception as cb_err:
                    logger.debug("Error callback failed: %s", cb_err)

    def stop(self):
        self.transcription_active = False
        self._stop_event.set()
        self._advance_session_token()
        if self.recorder_thread and self.recorder_thread.is_alive() and self.recorder_thread is not threading.current_thread():
            self.recorder_thread.join(timeout=1.0)
        self._reset_runtime_state()
        logger.info("STT stopped.")


_one_shot_model: "WhisperModel | None" = None
_one_shot_lock = threading.Lock()


def transcribe_once(audio_np: np.ndarray, language: str = "en") -> str:
    """
    One-shot Whisper transcription for Electron mode.
    Accepts float32 numpy array at 16 kHz mono; returns the transcript string.
    Thread-safe: serialised through _one_shot_lock (WhisperModel is not reentrant).
    """
    global _one_shot_model
    if _one_shot_model is None:
        with _one_shot_lock:
            if _one_shot_model is None:
                model_size = os.getenv("STT_MODEL_SIZE", "base")
                try:
                    _one_shot_model = WhisperModel(model_size, device="cpu", compute_type="int8")
                    logger.info("One-shot Whisper model loaded: %s", model_size)
                except Exception as exc:
                    logger.error("One-shot Whisper load failed: %s", exc)
                    return ""
    with _one_shot_lock:
        try:
            segments, _ = _one_shot_model.transcribe(
                audio_np,
                language=language,
                beam_size=3,
                condition_on_previous_text=False,
                vad_filter=True,
            )
            return " ".join(seg.text for seg in segments).strip()
        except Exception as exc:
            logger.error("One-shot transcription error: %s", exc)
            return ""


if __name__ == "__main__":
    stt = SpeechToText(model_size="base")
    try:
        stt.start_listening(lambda text, conf: print(f"You: {text} (conf: {conf:.2f})"), mode="command")
    except KeyboardInterrupt:
        stt.stop()
