"""
Local-first TTS with Piper primary and optional Edge fallback.
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
import hashlib
import logging
import os
import queue
import re
import shutil
import subprocess
import threading
import time
import uuid
from typing import Optional

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import edge_tts
import pygame

from backend.utils.voices import get_voice_profile, list_voices

logger = logging.getLogger(__name__)

CACHE_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "tts_cache")
os.makedirs(CACHE_DIR, exist_ok=True)


def _env_flag(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def resolve_provider_order(preferred_provider: str | None = None) -> list[str]:
    provider = (preferred_provider or os.getenv("TTS_PROVIDER", "piper")).strip().lower()
    allow_edge_fallback = _env_flag("TTS_ENABLE_EDGE_FALLBACK", default=True)
    piper_available = PiperProvider().is_available()

    if provider == "edge_fallback":
        return ["edge_fallback"]

    order = ["piper"]
    if allow_edge_fallback or not piper_available:
        order.append("edge_fallback")
    return order


def split_into_sentences(text: str) -> list[str]:
    chunks = re.split(r"([.!?]+[\s\n]+)", text)
    sentences = []
    current = ""

    for chunk in chunks:
        current += chunk
        if re.search(r"[.!?]+[\s\n]*$", chunk):
            if current.strip():
                sentences.append(current.strip())
            current = ""

    if current.strip():
        sentences.append(current.strip())

    if not sentences and text.strip():
        sentences.append(text.strip())

    return sentences


def chunk_text_for_tts(text: str, max_chars: int = 240) -> list[str]:
    sentences = split_into_sentences(text)
    chunks: list[str] = []
    current = ""

    for sentence in sentences:
        if not current:
            current = sentence
            continue

        candidate = f"{current} {sentence}".strip()
        if len(candidate) <= max_chars:
            current = candidate
            continue

        chunks.append(current)
        current = sentence

    if current:
        chunks.append(current)

    return chunks or [text.strip()]


def clean_for_tts(text: str) -> str:
    text = re.sub(r"```[\s\S]*?```", "", text)
    text = re.sub(r"`[^`]*`", "", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"(\*{1,3}|_{1,3})", "", text)
    text = re.sub(r"^#+\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"^\s*[-*•]\s+", "", text, flags=re.MULTILINE)
    text = re.sub(r"https?://\S+", "", text)
    text = re.sub(r"[ \t]{2,}", " ", text)
    text = re.sub(r"\n{2,}", "\n", text)
    return text.strip()


@dataclass
class SpeechRequest:
    text: str
    voice_id: str
    provider_preference: str | None
    request_id: str = field(default_factory=lambda: uuid.uuid4().hex)
    cancel_event: threading.Event = field(default_factory=threading.Event)
    done_event: threading.Event = field(default_factory=threading.Event)
    provider_used: str | None = None
    audio_path: str | None = None
    error: str | None = None


class BaseTTSProvider:
    name = "base"

    def is_available(self) -> bool:
        raise NotImplementedError

    def generate(self, request: SpeechRequest, voice_profile) -> Optional[str]:
        raise NotImplementedError


class PiperProvider(BaseTTSProvider):
    name = "piper"

    def __init__(self):
        self._executable = None

    def _find_executable(self) -> Optional[str]:
        if self._executable:
            return self._executable

        configured = os.getenv("PIPER_EXECUTABLE")
        candidates = [configured, "piper", "piper.exe"]
        for candidate in candidates:
            if not candidate:
                continue
            resolved = shutil.which(candidate) if os.path.basename(candidate) == candidate else candidate
            if resolved and os.path.exists(resolved):
                self._executable = resolved
                break

        return self._executable

    def is_available(self) -> bool:
        return bool(self._find_executable())

    def generate(self, request: SpeechRequest, voice_profile) -> Optional[str]:
        executable = self._find_executable()
        if not executable:
            logger.info("Piper executable not found; local TTS unavailable")
            return None

        cache_key = hashlib.md5(f"piper::{voice_profile.voice_id}::{voice_profile.piper_model}::{request.text}".encode("utf-8")).hexdigest()
        output_file = os.path.join(CACHE_DIR, f"{cache_key}.wav")
        if os.path.exists(output_file) and os.path.getsize(output_file) > 0:
            return output_file

        cmd = [
            executable,
            "--model",
            voice_profile.piper_model,
            "--output_file",
            output_file,
        ]

        data_dir = os.getenv("PIPER_DATA_DIR", "").strip()
        download_dir = os.getenv("PIPER_DOWNLOAD_DIR", "").strip()
        speaker_id = os.getenv("PIPER_SPEAKER_ID", "").strip()
        if data_dir:
            cmd.extend(["--data-dir", data_dir])
        if download_dir:
            cmd.extend(["--download-dir", download_dir])
        if speaker_id:
            cmd.extend(["--speaker", speaker_id])

        timeout = int(os.getenv("PIPER_TIMEOUT_SECONDS", "60"))
        try:
            result = subprocess.run(
                cmd,
                input=request.text,
                text=True,
                capture_output=True,
                timeout=timeout,
                check=False,
            )
        except Exception as exc:
            logger.warning("Piper generation failed: %s", exc)
            return None

        if result.returncode != 0:
            logger.warning("Piper exited with code %s: %s", result.returncode, result.stderr.strip())
            return None

        if not os.path.exists(output_file) or os.path.getsize(output_file) == 0:
            logger.warning("Piper did not produce a usable output file")
            return None

        return output_file


class EdgeTTSProvider(BaseTTSProvider):
    name = "edge_fallback"

    def is_available(self) -> bool:
        return True

    def generate(self, request: SpeechRequest, voice_profile) -> Optional[str]:
        logger.info(f"[Edge TTS] Generating with voice: {voice_profile.edge_voice}")
        cache_key = hashlib.md5(f"edge::{voice_profile.voice_id}::{voice_profile.edge_voice}::{request.text}".encode("utf-8")).hexdigest()
        output_file = os.path.join(CACHE_DIR, f"{cache_key}.mp3")

        if os.path.exists(output_file) and os.path.getsize(output_file) > 0:
            return output_file

        async def _generate():
            communicate = edge_tts.Communicate(request.text, voice_profile.edge_voice, rate="+5%", pitch="+0Hz")
            await communicate.save(output_file)

        try:
            asyncio.run(_generate())
        except Exception as exc:
            logger.warning("Edge TTS generation failed: %s", exc)
            return None

        if not os.path.exists(output_file) or os.path.getsize(output_file) == 0:
            return None

        return output_file


class SpeechManager:
    def __init__(self):
        self._generation_queue: queue.Queue[SpeechRequest] = queue.Queue()
        self._playback_queue: queue.Queue[SpeechRequest] = queue.Queue()
        self._providers = {
            "piper": PiperProvider(),
            "edge_fallback": EdgeTTSProvider(),
        }
        self._current_request: SpeechRequest | None = None
        self._current_voice_id: str | None = None
        self._playing_event = threading.Event()
        self._lock = threading.Lock()
        self._generator_thread: threading.Thread | None = None
        self._player_thread: threading.Thread | None = None
        self._mixer_initialized = False

    def _init_mixer(self):
        if self._mixer_initialized and pygame.mixer.get_init():
            return
        driver = os.getenv("TTS_AUDIO_DRIVER", "wasapi")
        os.environ["SDL_AUDIODRIVER"] = driver

        try:
            pygame.mixer.pre_init(22050, -16, 2, 512)
            pygame.init()
            pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
            self._mixer_initialized = True
        except pygame.error as exc:
            logger.warning("Mixer init failed (%s): %s", driver, exc)
            os.environ["SDL_AUDIODRIVER"] = "directsound"
            try:
                pygame.init()
                pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
                self._mixer_initialized = True
            except pygame.error as fallback_exc:
                logger.error("Mixer fallback failed: %s", fallback_exc)

    def _ensure_workers(self):
        if self._generator_thread is None or not self._generator_thread.is_alive():
            self._generator_thread = threading.Thread(target=self._generation_worker, daemon=True, name="TTS-Generator")
            self._generator_thread.start()

        if self._player_thread is None or not self._player_thread.is_alive():
            self._player_thread = threading.Thread(target=self._playback_worker, daemon=True, name="TTS-Player")
            self._player_thread.start()

    def _select_voice_profile(self, voice_id: str | None) -> tuple[str, object]:
        profile = get_voice_profile(voice_id)
        logger.info(f"[TTS] Selected voice_id={voice_id}, edge_voice={profile.edge_voice}")
        return profile.voice_id, profile

    def _generate_with_fallback(self, request: SpeechRequest, voice_profile) -> Optional[str]:
        for provider_name in resolve_provider_order(request.provider_preference):
            provider = self._providers.get(provider_name)
            if not provider or not provider.is_available():
                continue

            audio_path = provider.generate(request, voice_profile)
            if audio_path:
                request.provider_used = provider_name
                if provider_name != "piper":
                    logger.info("Using TTS fallback provider: %s", provider_name)
                return audio_path

        return None

    def _generation_worker(self):
        while True:
            request = self._generation_queue.get()
            try:
                if request.cancel_event.is_set():
                    request.done_event.set()
                    continue

                _, voice_profile = self._select_voice_profile(request.voice_id)
                audio_path = self._generate_with_fallback(request, voice_profile)
                if not audio_path:
                    request.error = "No TTS provider could synthesize this request."
                    request.done_event.set()
                    continue

                request.audio_path = audio_path
                if request.cancel_event.is_set():
                    request.done_event.set()
                    continue

                self._playback_queue.put(request)
            except Exception as exc:
                logger.error("TTS generation worker error: %s", exc)
                request.error = str(exc)
                request.done_event.set()
            finally:
                self._generation_queue.task_done()

    def _play_file(self, request: SpeechRequest):
        if not request.audio_path:
            logger.warning("[TTS Playback] No audio path!")
            return

        if not pygame.mixer.get_init():
            self._init_mixer()
            logger.info("[TTS Playback] Mixer initialized")

        file_exists = os.path.exists(request.audio_path)
        file_size = os.path.getsize(request.audio_path) if file_exists else 0
        logger.info(f"[TTS Playback] Playing: {request.audio_path} (exists: {file_exists}, size: {file_size} bytes)")
        
        # Stop any currently playing audio first
        try:
            if pygame.mixer.music.get_busy():
                pygame.mixer.music.stop()
                pygame.mixer.music.unload()
                logger.info("[TTS Playback] Stopped previous audio")
        except:
            pass
        
        pygame.mixer.music.load(request.audio_path)
        pygame.mixer.music.play()
        
        # Wait for playback to finish
        while pygame.mixer.music.get_busy():
            if request.cancel_event.is_set():
                pygame.mixer.music.stop()
                break
            time.sleep(0.02)
        
        logger.info("[TTS Playback] Finished")

    def _playback_worker(self):
        while True:
            request = self._playback_queue.get()
            try:
                if request.cancel_event.is_set():
                    request.done_event.set()
                    continue

                with self._lock:
                    self._current_request = request
                    self._current_voice_id = request.voice_id
                    self._playing_event.set()

                self._play_file(request)
            except Exception as exc:
                logger.error("TTS playback worker error: %s", exc)
                request.error = str(exc)
            finally:
                with self._lock:
                    if self._current_request is request:
                        self._current_request = None
                        self._current_voice_id = None
                        self._playing_event.clear()
                request.done_event.set()
                self._playback_queue.task_done()

    def enqueue(self, text: str, voice_id: str | None = None, provider: str | None = None) -> list[SpeechRequest]:
        self._ensure_workers()
        selected_voice_id, profile = self._select_voice_profile(voice_id)
        requests = []
        for chunk in chunk_text_for_tts(text):
            request = SpeechRequest(text=chunk, voice_id=selected_voice_id, provider_preference=provider)
            self._generation_queue.put(request)
            requests.append(request)
        return requests

    def stop_current(self):
        logger.info("TTS stop triggered")
        with self._lock:
            if self._current_request:
                self._current_request.cancel_event.set()
            self._playing_event.clear()
        try:
            if pygame.mixer.get_init():
                pygame.mixer.music.stop()
                pygame.mixer.music.unload()
        except Exception:
            pass

        while not self._generation_queue.empty():
            try:
                pending = self._generation_queue.get_nowait()
            except queue.Empty:
                break
            pending.cancel_event.set()
            pending.done_event.set()
            self._generation_queue.task_done()

        while not self._playback_queue.empty():
            try:
                pending = self._playback_queue.get_nowait()
            except queue.Empty:
                break
            pending.cancel_event.set()
            pending.done_event.set()
            self._playback_queue.task_done()

    def is_playing(self) -> bool:
        return self._playing_event.is_set()

    def get_status(self) -> dict:
        with self._lock:
            current_provider = self._current_request.provider_used if self._current_request else None
            current_request_id = self._current_request.request_id if self._current_request else None

        return {
            "playing": self.is_playing(),
            "queued": self._generation_queue.qsize() + self._playback_queue.qsize(),
            "active_provider": current_provider,
            "current_request_id": current_request_id,
            "current_voice_id": self._current_voice_id,
        }

    def get_voice_catalog(self) -> dict:
        piper_available = self._providers["piper"].is_available()
        edge_available = self._providers["edge_fallback"].is_available()
        edge_fallback_enabled = _env_flag("TTS_ENABLE_EDGE_FALLBACK", default=False) or not piper_available
        return {
            "default_provider": os.getenv("TTS_PROVIDER", "piper"),
            "edge_fallback_enabled": edge_fallback_enabled,
            "providers": {
                "piper": piper_available,
                "edge_fallback": edge_available,
            },
            "voices": list_voices(),
        }


_speech_manager = SpeechManager()


def speak(
    text: str,
    voice: str | None = None,
    block: bool = False,
    provider: str | None = None,
):
    """Queue speech and optionally wait until playback is finished."""
    text = clean_for_tts(text)
    if not text:
        return None

    requests = _speech_manager.enqueue(text, voice, provider=provider)
    if block:
        for request in requests:
            request.done_event.wait()
    return requests[-1].request_id if requests else None


def stop_current():
    _speech_manager.stop_current()


def stop():
    stop_current()


def is_playing() -> bool:
    return _speech_manager.is_playing()


def get_status() -> dict:
    return _speech_manager.get_status()


def get_voices() -> dict:
    return _speech_manager.get_voice_catalog()


if __name__ == "__main__":
    speak("Hello Boss! All systems online.", block=True)
