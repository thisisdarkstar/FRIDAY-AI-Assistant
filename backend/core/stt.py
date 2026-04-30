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

from backend.utils.redaction import redact_text
from backend.utils.voice_normalization import analyze_transcript
from backend.utils.voice_phrases import (
    ACTION_SINGLE_WORDS,
    CONFIRMATION_AFFIRMATIVE,
    CONFIRMATION_NEGATIVE,
    MEDIA_TOGGLE_COMMANDS,
)

logger = logging.getLogger(__name__)

_RMS_TARGET = 0.1     # target RMS level (~-20 dBFS) before Whisper inference
_RMS_MAX_GAIN = 10.0  # cap to avoid over-amplifying near-silence

_DEFAULT_WAKE_PROMPT = "The wake word is Friday."
_DEFAULT_WAKE_HOTWORDS = "Friday"
_DEFAULT_COMMAND_PROMPT = (
    "Friday is a Windows voice assistant. Common commands include opening apps, "
    "closing windows, browser tabs, screenshots, search, downloads, weather, "
    "reminders, clipboard, volume, brightness, mute, unmute, yes, no, play, pause, "
    "stop, and read the full response."
)
_DEFAULT_COMMAND_HOTWORDS = (
    "Friday Boss Chrome Edge Google YouTube WhatsApp screenshot clipboard "
    "volume brightness mute unmute weather reminder download search tab window "
    "yes no yeah yep nope play pause resume stop read full response"
)
_ALLOWED_IGNORED_COMMAND_PHRASES = (
    ACTION_SINGLE_WORDS
    | MEDIA_TOGGLE_COMMANDS
    | CONFIRMATION_AFFIRMATIVE
    | CONFIRMATION_NEGATIVE
)


def _env_for_mode(mode: str, key: str) -> tuple[str, str]:
    prefix = "WAKE" if mode == "wake" else "COMMAND"
    return f"{prefix}_STT_{key}", f"STT_{key}"


def _env_value_for_mode(mode: str, key: str, default: str | None = None) -> str | None:
    for name in _env_for_mode(mode, key):
        value = os.getenv(name)
        if value is not None and value.strip():
            return value.strip()
    return default


def _env_float_for_mode(
    mode: str,
    key: str,
    default: float,
    *,
    minimum: float | None = None,
    maximum: float | None = None,
) -> float:
    raw = _env_value_for_mode(mode, key)
    if raw is None:
        return default
    try:
        value = float(raw)
    except ValueError:
        return default
    if minimum is not None:
        value = max(minimum, value)
    if maximum is not None:
        value = min(maximum, value)
    return value


def _env_int_for_mode(
    mode: str,
    key: str,
    default: int,
    *,
    minimum: int | None = None,
    maximum: int | None = None,
) -> int:
    raw = _env_value_for_mode(mode, key)
    if raw is None:
        return default
    try:
        value = int(raw)
    except ValueError:
        return default
    if minimum is not None:
        value = max(minimum, value)
    if maximum is not None:
        value = min(maximum, value)
    return value


def _env_optional_text_for_mode(mode: str, key: str, default: str | None) -> str | None:
    value = _env_value_for_mode(mode, key, default)
    if value is None:
        return None
    if value.strip().lower() in {"0", "false", "none", "off"}:
        return None
    return value.strip()


def _parse_temperature(raw: str | None, default: float) -> float | list[float]:
    if not raw:
        return default
    try:
        if "," in raw:
            values = [float(part.strip()) for part in raw.split(",") if part.strip()]
            return values or default
        return float(raw)
    except ValueError:
        return default


class SpeechToText:
    MODE_CONFIGS = {
        "wake": {
            "vad_aggressiveness": 1,
            "silence_threshold_ms": 300,
            "min_recording_ms": 180,
            "short_recording_ms": 0,
            "max_recording_ms": 1800,
            "pre_roll_frames": 3,
            "beam_size": 1,
            "best_of": 1,
            "confidence_threshold": 0.30,
            "word_timestamps": False,
            "energy_gate": 0.0015,
            "noise_multiplier": 3.0,
            "vad_target_rms": 0.03,
            "vad_max_gain": 6.0,
            "speech_start_frames": 1,
            "no_speech_threshold": 0.65,
            "max_new_tokens": 12,
            "temperature": 0.0,
            "initial_prompt": _DEFAULT_WAKE_PROMPT,
            "hotwords": _DEFAULT_WAKE_HOTWORDS,
        },
        "command": {
            "vad_aggressiveness": 2,
            "silence_threshold_ms": 650,
            "min_recording_ms": 300,
            "short_recording_ms": 90,
            "max_recording_ms": 8000,
            "pre_roll_frames": 5,
            "beam_size": 3,
            "best_of": 3,
            "confidence_threshold": 0.35,
            "word_timestamps": False,
            "energy_gate": 0.0012,
            "noise_multiplier": 2.5,
            "vad_target_rms": 0.03,
            "vad_max_gain": 8.0,
            "speech_start_frames": 2,
            "no_speech_threshold": 0.55,
            "max_new_tokens": 96,
            "temperature": 0.0,
            "initial_prompt": _DEFAULT_COMMAND_PROMPT,
            "hotwords": _DEFAULT_COMMAND_HOTWORDS,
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
        self.input_latency = os.getenv("STT_INPUT_LATENCY", "low").strip() or None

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
        self.silence_threshold_ms = _env_int_for_mode(mode, "SILENCE_THRESHOLD_MS", config["silence_threshold_ms"], minimum=120)
        self.min_recording_ms = _env_int_for_mode(mode, "MIN_RECORDING_MS", config["min_recording_ms"], minimum=90)
        self.short_recording_ms = _env_int_for_mode(mode, "SHORT_RECORDING_MS", config.get("short_recording_ms", 0), minimum=0, maximum=self.min_recording_ms)
        self.max_recording_ms = _env_int_for_mode(mode, "MAX_RECORDING_MS", config["max_recording_ms"], minimum=self.min_recording_ms)
        self.pre_roll_frames = _env_int_for_mode(mode, "PRE_ROLL_FRAMES", config["pre_roll_frames"], minimum=0)
        self.beam_size = _env_int_for_mode(mode, "BEAM_SIZE", config["beam_size"], minimum=1, maximum=8)
        self.best_of = _env_int_for_mode(mode, "BEST_OF", config["best_of"], minimum=1, maximum=8)
        self.confidence_threshold = _env_float_for_mode(mode, "CONFIDENCE_THRESHOLD", config["confidence_threshold"], minimum=0.0, maximum=1.0)
        self.word_timestamps = config["word_timestamps"]
        self.energy_gate = _env_float_for_mode(mode, "ENERGY_GATE", config["energy_gate"], minimum=0.0)
        self.noise_multiplier = _env_float_for_mode(mode, "NOISE_MULTIPLIER", config["noise_multiplier"], minimum=1.0)
        self.vad_target_rms = _env_float_for_mode(mode, "VAD_TARGET_RMS", config["vad_target_rms"], minimum=0.001)
        self.vad_max_gain = _env_float_for_mode(mode, "VAD_MAX_GAIN", config["vad_max_gain"], minimum=1.0)
        self.speech_start_frames = _env_int_for_mode(mode, "SPEECH_START_FRAMES", config["speech_start_frames"], minimum=1, maximum=8)
        self.no_speech_threshold = _env_float_for_mode(mode, "NO_SPEECH_THRESHOLD", config["no_speech_threshold"], minimum=0.0, maximum=1.0)
        self.max_new_tokens = _env_int_for_mode(mode, "MAX_NEW_TOKENS", config["max_new_tokens"], minimum=0)
        self.temperature = _parse_temperature(_env_value_for_mode(mode, "TEMPERATURE"), config["temperature"])
        self.initial_prompt = _env_optional_text_for_mode(mode, "INITIAL_PROMPT", config["initial_prompt"])
        self.hotwords = _env_optional_text_for_mode(mode, "HOTWORDS", config["hotwords"])
        self.vad = webrtcvad.Vad(self.vad_aggressiveness)
        self.silence_threshold_frames = max(1, int(self.silence_threshold_ms / (self.block_duration * 1000)))
        self.min_speech_frames = max(1, int(self.min_recording_ms / (self.block_duration * 1000)))
        self.short_speech_frames = (
            max(1, int(self.short_recording_ms / (self.block_duration * 1000)))
            if self.short_recording_ms > 0
            else self.min_speech_frames
        )
        self.max_recording_frames = max(self.min_speech_frames, int(self.max_recording_ms / (self.block_duration * 1000)))
        self._noise_floor = max(1e-5, self.energy_gate / max(1.0, self.noise_multiplier))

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
        self._noise_floor = max(1e-5, self.energy_gate / max(1.0, self.noise_multiplier))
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
                latency=self.input_latency,
            ):
                logger.info("Recording started in %s mode", self.mode)
                while self.transcription_active and not self._stop_event.is_set():
                    sd.sleep(50)
        except Exception as exc:
            logger.error("Recorder error: %s", exc)
            self.transcription_active = False
            self._stop_event.set()

    @staticmethod
    def _block_rms(block: np.ndarray) -> float:
        return float(np.sqrt(np.mean(block ** 2)))

    def _update_noise_floor(self, rms: float) -> None:
        if rms <= 0:
            return
        alpha = 0.03
        self._noise_floor = max(1e-5, ((1.0 - alpha) * self._noise_floor) + (alpha * rms))

    def _adaptive_energy_gate(self) -> float:
        return max(self.energy_gate, self._noise_floor * self.noise_multiplier)

    def _float_block_to_pcm(self, block: np.ndarray, gain: float = 1.0) -> bytes:
        clipped = np.clip(block.flatten() * gain, -1.0, 1.0)
        pcm = (clipped * 32767.0).astype(np.int16)
        return pcm.tobytes()

    def _is_speech_block(self, block: np.ndarray) -> bool:
        rms = self._block_rms(block)
        if rms < self._adaptive_energy_gate():
            self._update_noise_floor(rms)
            return False

        vad_gain = 1.0
        if rms > 1e-6 and rms < self.vad_target_rms:
            vad_gain = min(self.vad_target_rms / rms, self.vad_max_gain)

        try:
            is_speech = self.vad.is_speech(self._float_block_to_pcm(block, gain=vad_gain), self.samplerate)
        except Exception as exc:
            logger.debug("VAD failure: %s", exc)
            return False
        if not is_speech:
            self._update_noise_floor(rms)
        return is_speech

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
            "best_of": self.best_of,
            "confidence_threshold": self.confidence_threshold,
            "word_timestamps": self.word_timestamps,
            "without_timestamps": not self.word_timestamps,
            "no_speech_threshold": self.no_speech_threshold,
            "max_new_tokens": self.max_new_tokens or None,
            "temperature": self.temperature,
            "initial_prompt": self.initial_prompt,
            "hotwords": self.hotwords,
            "sensitivity": int(os.getenv("VOICE_WAKE_SENSITIVITY", "6")),
            "callback": callback,
            "error_callback": getattr(callback, 'on_error', None) if callback else None,
        }

    def _has_enough_speech_for_transcription(self, speech_frames: int) -> bool:
        return speech_frames >= min(self.min_speech_frames, self.short_speech_frames)

    def _should_flush_utterance(self, speech_frames: int, silence_frames: int, total_frames: int) -> bool:
        return (
            self._has_enough_speech_for_transcription(speech_frames)
            and (
                silence_frames >= self.silence_threshold_frames
                or total_frames >= self.max_recording_frames
            )
        )

    def _should_discard_short_utterance(self, speech_frames: int, silence_frames: int) -> bool:
        return (
            silence_frames >= self.silence_threshold_frames
            and not self._has_enough_speech_for_transcription(speech_frames)
        )

    @staticmethod
    def _should_keep_ignored_transcript(normalized_text: str, mode: str) -> bool:
        if (mode or "command").lower() != "command":
            return False
        return normalized_text in _ALLOWED_IGNORED_COMMAND_PHRASES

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
        pending_speech_frames = 0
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
                        pending_speech_frames += 1
                        if pending_speech_frames < self.speech_start_frames:
                            continue
                        utterance_frames = list(pre_roll)
                        in_utterance = True
                        speech_frames = pending_speech_frames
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
                else:
                    pending_speech_frames = 0

                should_flush = in_utterance and self._should_flush_utterance(
                    speech_frames,
                    silence_frames,
                    len(utterance_frames),
                )
                should_discard = in_utterance and self._should_discard_short_utterance(
                    speech_frames,
                    silence_frames,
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
                    pending_speech_frames = 0
                    silence_frames = 0
                elif should_discard:
                    pre_roll.clear()
                    utterance_frames = []
                    in_utterance = False
                    speech_frames = 0
                    pending_speech_frames = 0
                    silence_frames = 0

        except KeyboardInterrupt:
            logger.info("Stopped by user.")
        finally:
            if utterance_frames and self._has_enough_speech_for_transcription(speech_frames):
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
            confidence = max(0.0, min(1.0, float(np.mean(segment_scores))))
            no_speech_scores = [
                float(getattr(segment, "no_speech_prob"))
                for segment in segments
                if getattr(segment, "no_speech_prob", None) is not None
            ]
            if no_speech_scores:
                confidence *= max(0.0, 1.0 - float(np.mean(no_speech_scores)))
            return confidence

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
            transcribe_kwargs = {
                "language": job["language"],
                "beam_size": job["beam_size"],
                "best_of": job["best_of"],
                "condition_on_previous_text": False,
                "vad_filter": False,       # webrtcvad already segmented speech; double-VAD wastes time
                "word_timestamps": job["word_timestamps"],
                "without_timestamps": job["without_timestamps"],
                "no_speech_threshold": job["no_speech_threshold"],
                "temperature": job["temperature"],
            }
            if job.get("max_new_tokens"):
                transcribe_kwargs["max_new_tokens"] = job["max_new_tokens"]
            if job.get("initial_prompt"):
                transcribe_kwargs["initial_prompt"] = job["initial_prompt"]
            if job.get("hotwords"):
                transcribe_kwargs["hotwords"] = job["hotwords"]

            segments_iter, info = self.model.transcribe(audio_data, **transcribe_kwargs)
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

            if analysis.should_ignore and not self._should_keep_ignored_transcript(
                analysis.normalized_text,
                job["mode"],
            ):
                logger.info("Ignoring %s transcript (%s): %s", job["mode"], analysis.ignore_reason, analysis.raw_text)
                return

            if confidence < job["confidence_threshold"]:
                logger.info("Ignoring low-confidence %s transcript: %s (%.2f)", job["mode"], analysis.normalized_text, confidence)
                return

            logger.info(
                "Transcribed [%s]: %s (%.2f)",
                job["mode"],
                redact_text(analysis.normalized_text, max_chars=160),
                confidence,
            )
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


if __name__ == "__main__":
    stt = SpeechToText(model_size="base")
    try:
        stt.start_listening(lambda text, conf: print(f"You: {text} (conf: {conf:.2f})"), mode="command")
    except KeyboardInterrupt:
        stt.stop()
