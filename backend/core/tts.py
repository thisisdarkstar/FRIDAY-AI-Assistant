"""
Local-first TTS with Piper primary and optional Edge fallback.
"""

from __future__ import annotations

import asyncio
from contextlib import contextmanager
from contextvars import ContextVar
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


# Singleton used only for availability checks - avoids repeated shutil.which() calls.
_piper_check_singleton: PiperProvider | None = None


def _piper_is_available() -> bool:
    global _piper_check_singleton
    if _piper_check_singleton is None:
        _piper_check_singleton = PiperProvider()
    return _piper_check_singleton.is_available()


def resolve_provider_order(preferred_provider: str | None = None) -> list[str]:
    provider = (preferred_provider or os.getenv("TTS_PROVIDER", "piper")).strip().lower()
    allow_edge_fallback = _env_flag("TTS_ENABLE_EDGE_FALLBACK", default=True)
    piper_available = _piper_is_available()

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


_CODE_FENCE_RE = re.compile(r"```(?:[\w.+-]+)?\s*\n", re.IGNORECASE)
_CODEISH_LINE_RE = re.compile(
    r"^\s*(?:"
    r"def\s+\w+|class\s+\w+|function\s+\w+|const\s+\w+|let\s+\w+|var\s+\w+|"
    r"import\s+\w+|from\s+\w+\s+import|return\b|if\b.+:|if\s*\(|for\b.+:|for\s*\(|while\b.+:|while\s*\(|"
    r"#include\s+[<\"]|public\s+class\s+\w+|module\.exports\b|export\s+default\b|"
    r"<(?:div|html|body|script|style|main|section|header|footer)\b"
    r")",
    re.IGNORECASE,
)


def _is_code_heavy_response(text: str) -> bool:
    raw = (text or "").strip()
    if not raw:
        return False

    if raw.count("```") >= 2 or _CODE_FENCE_RE.search(raw):
        return True

    codeish_lines = sum(
        1
        for line in raw.splitlines()
        if _CODEISH_LINE_RE.search(line.strip())
    )
    return codeish_lines >= 2


_SENTENCE_SPLIT_RE = re.compile(r'(?<=[.!?])\s+')
_DOWNLOAD_TO_PATH_RE = re.compile(
    r"^downloaded\s+(?P<filename>.+?)\s+to\s+(?P<path>(?:[a-zA-Z]:[\\/]|/).+?)[.?!]?$",
    re.IGNORECASE,
)
_RESULT_LIST_LINE_RE = re.compile(r"^\s*(?:\d+[.)]|[-*•])\s+")


def _first_sentences(text: str, n: int = 2) -> str:
    """Return up to n sentences from text."""
    parts = _SENTENCE_SPLIT_RE.split(text.strip())
    return " ".join(parts[:n])


def _summarize_utility_response_for_tts(raw: str, cleaned: str) -> str | None:
    download_match = _DOWNLOAD_TO_PATH_RE.match(cleaned)
    if download_match:
        filename = download_match.group("filename").strip()
        if filename:
            return f"Downloaded {filename}."
        return "Download complete."

    lines = [line.strip() for line in cleaned.splitlines() if line.strip()]
    result_list_lines = [line for line in lines if _RESULT_LIST_LINE_RE.match(line)]
    lower_cleaned = cleaned.lower()
    if (
        len(result_list_lines) >= 2
        or ("search results" in lower_cleaned and len(lines) >= 3)
        or ("results:" in lower_cleaned and len(lines) >= 3)
    ):
        n = len(result_list_lines) if result_list_lines else len(lines)
        count_phrase = f"I found {n} result{'s' if n != 1 else ''}." if n > 0 else "I found some results."
        first_result = ""
        if result_list_lines:
            first_text = _RESULT_LIST_LINE_RE.sub("", result_list_lines[0]).strip()
            if first_text:
                # Trim to ~80 chars so TTS stays snappy
                if len(first_text) > 80:
                    first_text = first_text[:77].rstrip() + "..."
                first_result = f" The first one is: {first_text}."
        return (
            f"{count_phrase}{first_result}"
            " Say 'read the full response' to hear all of them."
        )

    return None


def prepare_text_for_tts(text: str, summarize: bool = True) -> str:
    raw = (text or "").strip()
    if not raw:
        return ""

    if summarize:
        normalized = raw.lower()
        if (
            "## plan:" in normalized
            or "### steps" in normalized
            or "*plan saved to" in normalized
        ):
            return "The plan is complete and has been saved."

        if "saved to `" in raw and _is_code_heavy_response(raw):
            return "Done. I have generated the code and saved the file."

        if _is_code_heavy_response(raw):
            return "The code is ready. Say 'read the full response' if you'd like to hear the details."

    cleaned = clean_for_tts(raw)

    if summarize:
        utility_summary = _summarize_utility_response_for_tts(raw, cleaned)
        if utility_summary:
            return utility_summary

        if len(cleaned) > 280:
            summary = _first_sentences(cleaned, n=3)
            return summary + " Say 'read the full response' if you'd like to hear more."

    return cleaned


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

    def generate(self, request: SpeechRequest, voice_profile, event_loop: asyncio.AbstractEventLoop | None = None) -> Optional[str]:
        raise NotImplementedError


class _PersistentPiperSession:
    def __init__(self, process: subprocess.Popen, command: list[str]):
        self.process = process
        self.command = command
        self.ever_succeeded = False

    def _read_exact(self, size: int) -> bytes:
        stream = self.process.stdout
        if stream is None:
            raise RuntimeError("Persistent Piper session has no stdout stream")

        chunks = []
        remaining = size
        while remaining > 0:
            chunk = stream.read(remaining)
            if not chunk:
                raise RuntimeError("Persistent Piper process ended before emitting a full WAV payload")
            chunks.append(chunk)
            remaining -= len(chunk)
        return b"".join(chunks)

    def _read_single_wav(self) -> bytes:
        header = self._read_exact(12)
        if header[:4] != b"RIFF" or header[8:12] != b"WAVE":
            raise RuntimeError("Persistent Piper session did not emit WAV output")

        total_size = 8 + int.from_bytes(header[4:8], "little")
        if total_size < 12:
            raise RuntimeError("Persistent Piper session emitted an invalid WAV header")

        return header + self._read_exact(total_size - 12)

    def synthesize_to_file(self, text: str, output_file: str, timeout: int):
        if self.process.poll() is not None:
            raise RuntimeError("Persistent Piper session exited unexpectedly")
        if self.process.stdin is None:
            raise RuntimeError("Persistent Piper session has no stdin stream")

        normalized_text = " ".join(text.splitlines()).strip()
        if not normalized_text:
            raise RuntimeError("Cannot synthesize empty Piper text")

        result_queue: queue.Queue[bytes | Exception] = queue.Queue(maxsize=1)

        def _reader():
            try:
                result_queue.put(self._read_single_wav())
            except Exception as exc:  # pragma: no cover - exercised via timeout/error handling
                result_queue.put(exc)

        reader_thread = threading.Thread(target=_reader, daemon=True, name="Piper-WAV-Reader")
        reader_thread.start()

        self.process.stdin.write((normalized_text + "\n").encode("utf-8"))
        self.process.stdin.flush()

        try:
            result = result_queue.get(timeout=timeout)
        except queue.Empty as exc:
            raise TimeoutError("Timed out waiting for persistent Piper audio") from exc

        if isinstance(result, Exception):
            raise result

        with open(output_file, "wb") as handle:
            handle.write(result)

        self.ever_succeeded = True

    def close(self):
        try:
            if self.process.stdin:
                self.process.stdin.close()
        except Exception:
            pass

        try:
            if self.process.poll() is None:
                self.process.terminate()
                self.process.wait(timeout=2)
        except Exception:
            try:
                self.process.kill()
            except Exception:
                pass


class PiperProvider(BaseTTSProvider):
    name = "piper"

    def __init__(self):
        self._executable = None
        self._lock = threading.Lock()
        self._persistent_session: _PersistentPiperSession | None = None
        self._persistent_key: tuple[str, str, str, str, str] | None = None
        self._unsupported_persistent_keys: set[tuple[str, str, str, str, str]] = set()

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

    def _cache_path(self, request: SpeechRequest, voice_profile) -> str:
        cache_key = hashlib.md5(
            f"piper::{voice_profile.voice_id}::{voice_profile.piper_model}::{request.text}".encode("utf-8")
        ).hexdigest()
        return os.path.join(CACHE_DIR, f"{cache_key}.wav")

    def _voice_runtime_options(self) -> tuple[str, str, str]:
        return (
            os.getenv("PIPER_DATA_DIR", "").strip(),
            os.getenv("PIPER_DOWNLOAD_DIR", "").strip(),
            os.getenv("PIPER_SPEAKER_ID", "").strip(),
        )

    def _base_command(self, executable: str, voice_profile, output_target: str) -> list[str]:
        cmd = [
            executable,
            "--model",
            voice_profile.piper_model,
            "--output_file",
            output_target,
        ]

        data_dir, download_dir, speaker_id = self._voice_runtime_options()
        if data_dir:
            cmd.extend(["--data-dir", data_dir])
        if download_dir:
            cmd.extend(["--download-dir", download_dir])
        if speaker_id:
            cmd.extend(["--speaker", speaker_id])
        return cmd

    def _persistent_key_for(self, executable: str, voice_profile) -> tuple[str, str, str, str, str]:
        return (executable, voice_profile.piper_model, *self._voice_runtime_options())

    def _start_persistent_session(self, executable: str, voice_profile) -> _PersistentPiperSession:
        cmd = self._base_command(executable, voice_profile, "-")
        process = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            bufsize=0,
        )
        return _PersistentPiperSession(process=process, command=cmd)

    def _reset_persistent_session(self):
        if self._persistent_session is not None:
            self._persistent_session.close()
        self._persistent_session = None
        self._persistent_key = None

    def _generate_one_off(self, executable: str, request: SpeechRequest, voice_profile, output_file: str) -> bool:
        cmd = self._base_command(executable, voice_profile, output_file)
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
            logger.warning("Piper one-off generation failed: %s", exc)
            return False

        if result.returncode != 0:
            logger.warning("Piper exited with code %s: %s", result.returncode, result.stderr.strip())
            return False

        if not os.path.exists(output_file) or os.path.getsize(output_file) == 0:
            logger.warning("Piper did not produce a usable output file")
            return False

        return True

    def _generate_via_persistent_session(self, executable: str, request: SpeechRequest, voice_profile, output_file: str) -> bool:
        session_key = self._persistent_key_for(executable, voice_profile)
        timeout = int(os.getenv("PIPER_TIMEOUT_SECONDS", "60"))

        with self._lock:
            if session_key in self._unsupported_persistent_keys:
                return False

            if self._persistent_session is None or self._persistent_key != session_key:
                self._reset_persistent_session()
                self._persistent_session = self._start_persistent_session(executable, voice_profile)
                self._persistent_key = session_key
            elif self._persistent_session.process.poll() is not None:
                self._reset_persistent_session()
                self._persistent_session = self._start_persistent_session(executable, voice_profile)
                self._persistent_key = session_key

            session = self._persistent_session
            if session is None:
                return False

            try:
                session.synthesize_to_file(request.text, output_file, timeout=timeout)
                return True
            except Exception as exc:
                logger.warning("Persistent Piper generation failed: %s", exc)
                had_success = session.ever_succeeded
                self._reset_persistent_session()

                if not had_success:
                    self._unsupported_persistent_keys.add(session_key)
                    return False

                try:
                    self._persistent_session = self._start_persistent_session(executable, voice_profile)
                    self._persistent_key = session_key
                    self._persistent_session.synthesize_to_file(request.text, output_file, timeout=timeout)
                    return True
                except Exception as retry_exc:
                    logger.warning("Persistent Piper restart failed: %s", retry_exc)
                    self._reset_persistent_session()
                    return False

    def generate(self, request: SpeechRequest, voice_profile, event_loop: asyncio.AbstractEventLoop | None = None) -> Optional[str]:
        executable = self._find_executable()
        if not executable:
            logger.info("Piper executable not found; local TTS unavailable")
            return None

        if not voice_profile.piper_model:
            logger.info("No Piper model configured for voice %s; skipping local TTS", voice_profile.voice_id)
            return None

        output_file = self._cache_path(request, voice_profile)
        if os.path.exists(output_file) and os.path.getsize(output_file) > 0:
            return output_file

        if self._generate_via_persistent_session(executable, request, voice_profile, output_file):
            return output_file

        if self._generate_one_off(executable, request, voice_profile, output_file):
            return output_file

        return None


class EdgeTTSProvider(BaseTTSProvider):
    name = "edge_fallback"

    def is_available(self) -> bool:
        return True

    def generate(self, request: SpeechRequest, voice_profile, event_loop: asyncio.AbstractEventLoop | None = None) -> Optional[str]:
        logger.info(f"[Edge TTS] Generating with voice: {voice_profile.edge_voice}")
        cache_key = hashlib.md5(f"edge::{voice_profile.voice_id}::{voice_profile.edge_voice}::{request.text}".encode("utf-8")).hexdigest()
        output_file = os.path.join(CACHE_DIR, f"{cache_key}.mp3")

        if os.path.exists(output_file) and os.path.getsize(output_file) > 0:
            return output_file

        async def _generate():
            communicate = edge_tts.Communicate(
                request.text,
                voice_profile.edge_voice,
                rate=os.getenv("EDGE_TTS_RATE", "+15%"),
                pitch="+0Hz",
            )
            await communicate.save(output_file)

        owns_loop = event_loop is None
        loop = event_loop or asyncio.new_event_loop()
        try:
            loop.run_until_complete(_generate())
        except Exception as exc:
            logger.warning("Edge TTS generation failed: %s", exc)
            return None
        finally:
            if owns_loop:
                loop.close()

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
        self._current_generation_request: SpeechRequest | None = None
        self._current_voice_id: str | None = None
        self._current_text: str | None = None
        self._previous_request_text: str | None = None
        self._playing_event = threading.Event()
        self._finished_event = threading.Event()
        self._finished_event.set()
        self._lock = threading.Lock()
        self._generator_thread: threading.Thread | None = None
        self._player_thread: threading.Thread | None = None
        self._mixer_initialized = False
        self._playback_complete_event = threading.Event()
        self._pygame_event_thread: threading.Thread | None = None
        self._music_end_event_type: int | None = None
        self._barge_in_active = False
        self._barge_in_timer: threading.Timer | None = None
        self._barge_in_token = 0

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
            self._ensure_pygame_event_pump()
        except pygame.error as exc:
            logger.warning("Mixer init failed (%s): %s", driver, exc)
            os.environ["SDL_AUDIODRIVER"] = "directsound"
            try:
                pygame.init()
                pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
                self._mixer_initialized = True
                self._ensure_pygame_event_pump()
            except pygame.error as fallback_exc:
                logger.error("Mixer fallback failed: %s", fallback_exc)

    def _ensure_pygame_event_pump(self):
        if self._music_end_event_type is None:
            self._music_end_event_type = pygame.USEREVENT + 1
            pygame.mixer.music.set_endevent(self._music_end_event_type)

        if self._pygame_event_thread is None or not self._pygame_event_thread.is_alive():
            self._pygame_event_thread = threading.Thread(
                target=self._pygame_event_worker,
                daemon=True,
                name="TTS-PygameEvents",
            )
            self._pygame_event_thread.start()

    def _pygame_event_worker(self):
        while True:
            try:
                event = pygame.event.wait()
            except pygame.error as exc:  # pragma: no cover - depends on local mixer/event state
                logger.debug("Pygame event worker stopped: %s", exc)
                return

            if self._music_end_event_type is not None and event.type == self._music_end_event_type:
                self._playback_complete_event.set()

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

    def _generate_with_fallback(self, request: SpeechRequest, voice_profile, event_loop: asyncio.AbstractEventLoop | None = None) -> Optional[str]:
        for provider_name in resolve_provider_order(request.provider_preference):
            provider = self._providers.get(provider_name)
            if not provider or not provider.is_available():
                continue

            audio_path = provider.generate(request, voice_profile, event_loop=event_loop)
            if audio_path:
                request.provider_used = provider_name
                if provider_name != "piper":
                    logger.info("Using TTS fallback provider: %s", provider_name)
                return audio_path

        return None

    def _cancel_barge_in_timer_locked(self):
        if self._barge_in_timer is not None:
            self._barge_in_timer.cancel()
            self._barge_in_timer = None

    def _clear_barge_in_locked(self, *, cancel_timer: bool = True):
        if cancel_timer:
            self._cancel_barge_in_timer_locked()
        self._barge_in_active = False

    def _resume_from_barge_in(self, request_id: str, token: int):
        with self._lock:
            if token != self._barge_in_token:
                return

            request = self._current_request
            if not self._barge_in_active:
                self._barge_in_timer = None
                return

            if request is None or request.cancel_event.is_set() or request.request_id != request_id:
                self._barge_in_active = False
                self._barge_in_timer = None
                return

            self._barge_in_active = False
            self._barge_in_timer = None

        try:
            if pygame.mixer.get_init():
                pygame.mixer.music.unpause()
        except Exception as exc:
            logger.debug("TTS barge-in resume failed: %s", exc)

    def _generation_worker(self):
        event_loop = asyncio.new_event_loop()
        asyncio.set_event_loop(event_loop)
        while True:
            request = self._generation_queue.get()
            try:
                if request.cancel_event.is_set():
                    request.done_event.set()
                    continue

                with self._lock:
                    self._current_generation_request = request

                _, voice_profile = self._select_voice_profile(request.voice_id)
                audio_path = self._generate_with_fallback(request, voice_profile, event_loop=event_loop)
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
                with self._lock:
                    if self._current_generation_request is request:
                        self._current_generation_request = None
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

        self._playback_complete_event.clear()
        if self._music_end_event_type is not None:
            try:
                pygame.event.clear(self._music_end_event_type)
            except pygame.error:
                pass

        # Stop any currently playing audio first
        try:
            if pygame.mixer.music.get_busy():
                pygame.mixer.music.stop()
                pygame.mixer.music.unload()
                logger.info("[TTS Playback] Stopped previous audio")
        except Exception:
            pass

        pygame.mixer.music.load(request.audio_path)
        pygame.mixer.music.play()
        with self._lock:
            pause_for_barge_in = (
                self._barge_in_active
                and self._current_request is request
                and not request.cancel_event.is_set()
            )
        if pause_for_barge_in:
            try:
                pygame.mixer.music.pause()
            except Exception as exc:
                logger.debug("TTS barge-in pause after play failed: %s", exc)

        # 120 s hard cap per chunk: guards against MUSIC_END never firing (e.g.
        # corrupt audio).  Completion events are global pygame events, so verify
        # the mixer is no longer busy before accepting one; otherwise a stale
        # end event from the previous chunk can make long responses skip ahead.
        deadline = time.monotonic() + 120
        while not request.cancel_event.is_set():
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                logger.warning("[TTS Playback] Completion event timed out - assuming finished")
                break

            event_seen = self._playback_complete_event.wait(timeout=min(0.5, remaining))
            still_busy = False
            try:
                still_busy = bool(pygame.mixer.get_init() and pygame.mixer.music.get_busy())
            except Exception:
                pass

            with self._lock:
                paused_for_barge_in = (
                    self._barge_in_active
                    and self._current_request is request
                    and not request.cancel_event.is_set()
                )

            if event_seen:
                self._playback_complete_event.clear()
                if still_busy or paused_for_barge_in:
                    continue
                break

            if not still_busy and not paused_for_barge_in:
                break

        if request.cancel_event.is_set():
            try:
                pygame.mixer.music.stop()
            except Exception:
                pass

        logger.info("[TTS Playback] Finished")

    def _playback_worker(self):
        while True:
            request = self._playback_queue.get()
            try:
                if request.cancel_event.is_set():
                    request.done_event.set()
                    continue

                with self._lock:
                    self._clear_barge_in_locked(cancel_timer=True)
                    self._current_request = request
                    self._current_voice_id = request.voice_id
                    self._current_text = request.text
                    self._playing_event.set()
                    self._finished_event.clear()

                self._play_file(request)
            except Exception as exc:
                logger.error("TTS playback worker error: %s", exc)
                request.error = str(exc)
            finally:
                with self._lock:
                    if self._current_request is request:
                        self._previous_request_text = request.text
                        self._current_request = None
                        self._current_voice_id = None
                        self._current_text = None
                        self._playing_event.clear()
                        self._finished_event.set()
                        self._clear_barge_in_locked(cancel_timer=True)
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

    def request_barge_in_hold(self, hold_ms: int = 1200) -> dict:
        hold_ms = max(150, min(5000, int(hold_ms or 1200)))

        with self._lock:
            request = self._current_request
            if request is None or request.cancel_event.is_set() or not self._playing_event.is_set():
                pass
            else:
                self._barge_in_token += 1
                token = self._barge_in_token
                self._barge_in_active = True
                self._cancel_barge_in_timer_locked()
                self._barge_in_timer = threading.Timer(
                    hold_ms / 1000.0,
                    self._resume_from_barge_in,
                    args=(request.request_id, token),
                )
                self._barge_in_timer.daemon = True
                self._barge_in_timer.start()

                try:
                    if pygame.mixer.get_init():
                        pygame.mixer.music.pause()
                except Exception as exc:
                    logger.debug("TTS barge-in pause failed: %s", exc)

        return self.get_status()

    def stop_current(self):
        logger.info("TTS stop triggered")
        with self._lock:
            self._clear_barge_in_locked(cancel_timer=True)
            if self._current_request:
                self._current_request.cancel_event.set()
            if self._current_generation_request:
                self._current_generation_request.cancel_event.set()
                self._current_generation_request.done_event.set()
            self._playing_event.clear()
        try:
            if pygame.mixer.get_init():
                pygame.mixer.music.stop()
                pygame.mixer.music.unload()
        except Exception:
            pass
        self._playback_complete_event.set()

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

    def wait_until_quiet(self, timeout: float | None = None) -> bool:
        """Block until TTS playback finishes. Returns True if completed, False if timed out."""
        return self._finished_event.wait(timeout=timeout)

    def get_status(self) -> dict:
        with self._lock:
            current_request = self._current_request
            current_generation_request = self._current_generation_request
            current_provider = current_request.provider_used if current_request else None
            current_request_id = current_request.request_id if current_request else None
            current_text = current_request.text if current_request else None
            current_generation_text = (
                current_generation_request.text
                if current_generation_request and not current_generation_request.cancel_event.is_set()
                else None
            )
            echo_reference_parts = [
                part for part in (self._previous_request_text, current_text, current_generation_text) if part
            ]
            queued_count = self._generation_queue.qsize() + self._playback_queue.qsize()
            if current_generation_request and not current_generation_request.cancel_event.is_set():
                queued_count += 1
            playback_active = bool(
                self._playing_event.is_set()
                and current_request is not None
                and not current_request.cancel_event.is_set()
            )
            speech_active = playback_active or queued_count > 0
            barge_in_active = bool(
                self._barge_in_active
                and current_request is not None
                and not current_request.cancel_event.is_set()
            )

        return {
            "playing": speech_active,
            "queued": queued_count,
            "active_provider": current_provider,
            "current_request_id": current_request_id,
            "current_text": current_text,
            "echo_reference_text": " ".join(echo_reference_parts).strip(),
            "barge_in_active": barge_in_active,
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
_last_full_response: str = ""
_request_voice_id: ContextVar[str | None] = ContextVar("tts_request_voice_id", default=None)


@contextmanager
def voice_context(voice: str | None):
    """Make backend-internal TTS calls inherit the selected request voice."""
    selected = (voice or "").strip() or None
    token = _request_voice_id.set(selected)
    try:
        yield selected
    finally:
        _request_voice_id.reset(token)


def speak(
    text: str,
    voice: str | None = None,
    block: bool = False,
    provider: str | None = None,
    gender: str | None = None,
    summarize: bool = True,
):
    """Queue speech and optionally wait until playback is finished."""
    global _last_full_response
    raw = (text or "").strip()
    if not raw:
        return None

    _last_full_response = raw
    prepared = prepare_text_for_tts(raw, summarize=summarize)
    if not prepared:
        return None

    # Legacy compatibility: older call sites still pass gender rather than a voice id.
    _ = gender
    effective_voice = voice or _request_voice_id.get()
    requests = _speech_manager.enqueue(prepared, effective_voice, provider=provider)
    if block:
        for request in requests:
            request.done_event.wait()
    return requests[-1].request_id if requests else None


def speak_full(voice: str | None = None, provider: str | None = None) -> str | None:
    """Speak the last response in full, bypassing summarization."""
    if not _last_full_response:
        return None
    return speak(_last_full_response, voice=voice, provider=provider, summarize=False)


def stop_current():
    _speech_manager.stop_current()


def request_barge_in(hold_ms: int = 1200) -> dict:
    return _speech_manager.request_barge_in_hold(hold_ms=hold_ms)


def stop():
    stop_current()


def is_playing() -> bool:
    return _speech_manager.is_playing()


def wait_until_quiet(timeout: float | None = None) -> bool:
    """Block until TTS playback finishes. Returns True if completed, False if timed out."""
    return _speech_manager.wait_until_quiet(timeout=timeout)


def get_status() -> dict:
    return _speech_manager.get_status()


def get_voices() -> dict:
    return _speech_manager.get_voice_catalog()


if __name__ == "__main__":
    speak("Hello Boss! All systems online.", block=True)
