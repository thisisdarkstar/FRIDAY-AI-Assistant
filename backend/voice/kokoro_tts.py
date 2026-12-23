"""
FRIDAY Offline Neural Text-to-Speech Engine
Powered by Kokoro-82M ONNX Runtime with Edge-TTS Fallback & Instant Barge-In Cancellation.
"""

import asyncio
from collections import OrderedDict
import hashlib
import logging
import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import numpy as np

logger = logging.getLogger(__name__)

_PROJECT_ROOT = Path(__file__).resolve().parents[2]
TTS_CACHE_DIR = _PROJECT_ROOT / "data" / "tts_cache"
TTS_CACHE_DIR.mkdir(parents=True, exist_ok=True)


AVAILABLE_VOICES = [
    # Indian English Voices
    {"id": "en-IN-NeerjaExpressiveNeural", "name": "Neerja (Expressive)", "gender": "Female", "locale": "en-IN", "category": "Indian English", "description": "Expressive & Natural Indian English"},
    {"id": "en-IN-NeerjaNeural", "name": "Neerja", "gender": "Female", "locale": "en-IN", "category": "Indian English", "description": "Crisp Indian English Voice"},
    {"id": "en-IN-PrabhatNeural", "name": "Prabhat", "gender": "Male", "locale": "en-IN", "category": "Indian English", "description": "Natural Indian English Male Voice"},
    
    # US English Voices
    {"id": "en-US-AvaMultilingualNeural", "name": "Ava (Natural)", "gender": "Female", "locale": "en-US", "category": "US English", "description": "Expressive, Caring & Natural Conversation"},
    {"id": "en-US-AndrewMultilingualNeural", "name": "Andrew (Natural)", "gender": "Male", "locale": "en-US", "category": "US English", "description": "Warm, Authentic & Balanced Voice"},
    {"id": "en-US-AriaNeural", "name": "Aria (Default)", "gender": "Female", "locale": "en-US", "category": "US English", "description": "Flagship Expressive AI Assistant"},
    {"id": "en-US-JennyNeural", "name": "Jenny", "gender": "Female", "locale": "en-US", "category": "US English", "description": "Warm Conversational Assistant"},
    {"id": "en-US-GuyNeural", "name": "Guy", "gender": "Male", "locale": "en-US", "category": "US English", "description": "Natural & Calm Male Voice"},
    {"id": "en-US-AvaNeural", "name": "Ava", "gender": "Female", "locale": "en-US", "category": "US English", "description": "Pleasant Expressive Voice"},
    {"id": "en-US-AndrewNeural", "name": "Andrew", "gender": "Male", "locale": "en-US", "category": "US English", "description": "Friendly & Warm Male Voice"},
    {"id": "en-US-ChristopherNeural", "name": "Christopher", "gender": "Male", "locale": "en-US", "category": "US English", "description": "Professional Male Voice"},
    {"id": "en-US-EmmaMultilingualNeural", "name": "Emma", "gender": "Female", "locale": "en-US", "category": "US English", "description": "Expressive Multilingual Voice"},
    {"id": "en-US-BrianMultilingualNeural", "name": "Brian", "gender": "Male", "locale": "en-US", "category": "US English", "description": "Deep Multilingual Voice"},
    {"id": "en-US-EricNeural", "name": "Eric", "gender": "Male", "locale": "en-US", "category": "US English", "description": "Dynamic & Energetic Voice"},
    {"id": "en-US-AnaNeural", "name": "Ana", "gender": "Female", "locale": "en-US", "category": "US English", "description": "Gentle & Clear Voice"},
    {"id": "en-US-MichelleNeural", "name": "Michelle", "gender": "Female", "locale": "en-US", "category": "US English", "description": "Smooth & Engaging Voice"},
    {"id": "en-US-SteffanNeural", "name": "Steffan", "gender": "Male", "locale": "en-US", "category": "US English", "description": "Sharp & Articulate Voice"},

    # British English Voices
    {"id": "en-GB-SoniaNeural", "name": "Sonia", "gender": "Female", "locale": "en-GB", "category": "British English", "description": "Refined & Elegant British Voice"},
    {"id": "en-GB-RyanNeural", "name": "Ryan", "gender": "Male", "locale": "en-GB", "category": "British English", "description": "Professional British Male Voice"},
    {"id": "en-GB-LibbyNeural", "name": "Libby", "gender": "Female", "locale": "en-GB", "category": "British English", "description": "Conversational British Voice"},
    {"id": "en-GB-MaisieNeural", "name": "Maisie", "gender": "Female", "locale": "en-GB", "category": "British English", "description": "Bright & Cheerful British Voice"},
    {"id": "en-GB-ThomasNeural", "name": "Thomas", "gender": "Male", "locale": "en-GB", "category": "British English", "description": "Warm British Male Voice"},

    # Australian & Other English
    {"id": "en-AU-NatashaNeural", "name": "Natasha", "gender": "Female", "locale": "en-AU", "category": "Australian English", "description": "Natural Australian Voice"},
    {"id": "en-AU-WilliamMultilingualNeural", "name": "William", "gender": "Male", "locale": "en-AU", "category": "Australian English", "description": "Multilingual Australian Male Voice"},
    {"id": "en-CA-ClaraNeural", "name": "Clara", "gender": "Female", "locale": "en-CA", "category": "Canadian English", "description": "Clear Canadian Voice"},
    {"id": "en-IE-EmilyNeural", "name": "Emily", "gender": "Female", "locale": "en-IE", "category": "Irish English", "description": "Natural Irish Voice"},
]


class KokoroTTSEngine:
    """
    Studio-quality neural TTS with Edge-TTS & Kokoro support,
    comprehensive emoji stripping, and dynamic voice selection.
    """

    def __init__(
        self,
        model_path: Optional[str] = None,
        voices_path: Optional[str] = None,
        default_voice: Optional[str] = None,
        speed: float = 1.0
    ):
        self.model_path = model_path or str(_PROJECT_ROOT / "data" / "models" / "kokoro-v0_19.onnx")
        self.voices_path = voices_path or str(_PROJECT_ROOT / "data" / "models" / "voices.bin")
        self._mem_cache: "OrderedDict[str, Tuple[np.ndarray, int]]" = OrderedDict()
        self._mem_cache_max = 64
        
        stored_voice = None
        try:
            from backend.memory.store import memory_store
            stored_voice = memory_store.get_preference("active_voice")
        except Exception:
            pass

        self.current_voice = default_voice or stored_voice or os.getenv("TTS_DEFAULT_VOICE", "en-US-AriaNeural")
        self.default_voice = self.current_voice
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

    def set_voice(self, voice_id: str) -> bool:
        """Dynamically set and persist active TTS voice."""
        if not voice_id or not voice_id.strip():
            return False
        self.current_voice = voice_id.strip()
        try:
            from backend.memory.store import memory_store
            memory_store.set_preference("active_voice", self.current_voice)
        except Exception as e:
            logger.debug(f"Could not persist active_voice: {e}")
        logger.info(f"Active TTS voice set & persisted to: '{self.current_voice}'")
        return True

    def get_available_voices(self) -> list:
        """Return list of all supported TTS voices."""
        return AVAILABLE_VOICES

    def resolve_voice_by_name(self, query: str) -> Optional[dict]:
        """Resolve a natural speech query (e.g. 'Prabhat', 'Indian male', 'Sonia', 'British') to a voice profile."""
        if not query or not str(query).strip():
            return None
        q = str(query).lower().strip().replace("-", " ").replace("_", " ")

        # 1. Exact ID match
        for v in AVAILABLE_VOICES:
            if v["id"].lower() == str(query).lower().strip():
                return v

        # 2. Exact or word-level name match (e.g. "Prabhat", "Neerja", "Aria", "Guy")
        tokens = set(re.findall(r'\b[a-z0-9]+\b', q))
        for v in AVAILABLE_VOICES:
            name_clean = v["name"].lower().replace("(", "").replace(")", "").replace("default", "").replace("natural", "").strip()
            if name_clean in tokens or q == name_clean or v["id"].lower() == f"en-us-{q}neural" or v["id"].lower() == f"en-in-{q}neural" or v["id"].lower() == f"en-gb-{q}neural":
                return v

        # 3. Keyword / Accent / Gender resolution using token sets (prevents "female" containing "male")
        has_female = bool({"female", "girl", "woman", "lady", "she", "her"} & tokens)
        has_male = bool({"male", "boy", "man", "guy", "gentleman", "he", "his"} & tokens) and not has_female
        has_indian = bool({"indian", "hindi", "desi", "india"} & tokens)
        has_british = bool({"british", "uk", "english", "england"} & tokens)
        has_us = bool({"american", "us", "usa", "america"} & tokens)
        has_aussie = bool({"australian", "aussie", "australia"} & tokens)
        has_irish = bool({"irish", "ireland"} & tokens)
        has_canadian = bool({"canadian", "canada"} & tokens)

        if has_indian:
            return next((v for v in AVAILABLE_VOICES if v["id"] == ("en-IN-PrabhatNeural" if has_male else "en-IN-NeerjaNeural")), AVAILABLE_VOICES[0])
        if has_british:
            return next((v for v in AVAILABLE_VOICES if v["id"] == ("en-GB-RyanNeural" if has_male else "en-GB-SoniaNeural")), AVAILABLE_VOICES[15])
        if has_aussie:
            return next((v for v in AVAILABLE_VOICES if v["id"] == ("en-AU-WilliamMultilingualNeural" if has_male else "en-AU-NatashaNeural")), None)
        if has_irish:
            return next((v for v in AVAILABLE_VOICES if v["id"] == "en-IE-EmilyNeural"), None)
        if has_canadian:
            return next((v for v in AVAILABLE_VOICES if v["id"] == "en-CA-ClaraNeural"), None)
        if has_us:
            return next((v for v in AVAILABLE_VOICES if v["id"] == ("en-US-GuyNeural" if has_male else "en-US-AriaNeural")), AVAILABLE_VOICES[3])

        # 4. Gender alone
        if has_male:
            return next((v for v in AVAILABLE_VOICES if v["gender"] == "Male"), AVAILABLE_VOICES[2])
        if has_female:
            return next((v for v in AVAILABLE_VOICES if v["gender"] == "Female"), AVAILABLE_VOICES[0])

        return None

    def _clean_speech_text(self, text: str) -> str:
        """Sanitize text to ensure clean, human-like voice synthesis without reading emojis or technical chatter."""
        import re

        clean = text.strip()
        if not clean:
            return ""

        # 1. Remove XML / HTML tags like <tool_call>...</tool_call>
        clean = re.sub(r'<[^>]+>', '', clean)

        # 2. If raw JSON was passed, replace with natural response
        if clean.startswith("{") and ("name" in clean or "arguments" in clean):
            return "Working on it."

        # 3. Strip ALL Unicode Emojis, Dingbats, Pictographs, and Variation Selectors
        # This prevents TTS from pronouncing "smiling face with smiling eyes", "rocket", "party popper", etc.
        emoji_pattern = re.compile(
            r"[\U00010000-\U0010ffff]|"  # Supplementary Multilingual Plane (All standard Emojis)
            r"[\u2600-\u27BF]|"          # Miscellaneous Symbols & Dingbats
            r"[\u2300-\u23FF]|"          # Miscellaneous Technical
            r"[\u2B50-\u2B55]|"          # Star & shape symbols
            r"[\uFE00-\uFE0F]|"          # Variation Selectors
            r"[\u200D]",                 # Zero Width Joiner
            flags=re.UNICODE
        )
        clean = emoji_pattern.sub('', clean)

        # 4. Strip common text-based emoticons (:), :-), :D, <3, etc.) - protect timestamps (14:30), ratios (3:4), list numbers
        clean = re.sub(r'(?<![a-zA-Z0-9])(?:[:=;][\-]?[)D(\]pPoO]|(?::3)|(?:<3+)|(?:\^_\^))(?![a-zA-Z0-9])', '', clean)

        # 5. Simplify spoken URLs & file paths so TTS never spells slashes or drive letters
        clean = re.sub(r'https?://(?:www\.)?youtube\.com[^\s]*', 'YouTube', clean, flags=re.IGNORECASE)
        clean = re.sub(r'https?://(?:www\.)?google\.com[^\s]*', 'Google', clean, flags=re.IGNORECASE)
        clean = re.sub(r'https?://(?:www\.)?github\.com[^\s]*', 'GitHub', clean, flags=re.IGNORECASE)
        clean = re.sub(r'https?://(?:www\.)?reddit\.com[^\s]*', 'Reddit', clean, flags=re.IGNORECASE)
        clean = re.sub(r'https?://(?:www\.)?([a-zA-Z0-9_-]+)\.[a-z]{2,}[^\s]*', r'\1', clean, flags=re.IGNORECASE)
        clean = re.sub(r'\b[A-Za-z]:\\(?:[^\s\\/:*?"<>|]+\\)*([^\s\\/:*?"<>|]+)', r'\1', clean)

        # 6. Strip robotic function explanations
        clean = re.sub(r'The function [`\'"]?([a-zA-Z0-9_-]+)[`\'"]? was called with.*?(It successfully launched|The target URL).*?\.', r'Opening \1 for you.', clean, flags=re.IGNORECASE | re.DOTALL)
        clean = re.sub(r'The function [`\'"]?([a-zA-Z0-9_-]+)[`\'"]? was called.*?\.', '', clean, flags=re.IGNORECASE)

        # 7. Preserve line/bullet cadence and normalize symbols/units for natural spoken cadence
        clean = re.sub(r'(?m)^\s*(?:[-•*+]|\d+\.)\s+', '', clean)
        clean = re.sub(r'(?<![.!?,;:\n])\s*\n+\s*', '. ', clean)
        clean = re.sub(r'\s*\n+\s*', ' ', clean)
        clean = clean.replace("`", "").replace("*", "").replace("#", "")
        clean = re.sub(r'\s*(?:—|–|--)\s*', ', ', clean)
        clean = re.sub(r'\s*\|\s*', ', ', clean)
        clean = re.sub(r'\s+&\s+', ' and ', clean)
        clean = re.sub(r'(\d{3,4})\s*[xX×]\s*(\d{3,4})', r'\1 by \2', clean)
        clean = re.sub(r'(\d+(?:\.\d+)?)\s*°\s*C\b', r'\1 degrees Celsius', clean, flags=re.IGNORECASE)
        clean = re.sub(r'(\d+(?:\.\d+)?)\s*°\s*F\b', r'\1 degrees Fahrenheit', clean, flags=re.IGNORECASE)
        clean = re.sub(r'(\d+(?:\.\d+)?)\s*ms\b', r'\1 milliseconds', clean, flags=re.IGNORECASE)
        clean = re.sub(r'(\d+(?:\.\d+)?)\s*GB\b', r'\1 gigabytes', clean)
        clean = re.sub(r'(\d+(?:\.\d+)?)\s*MB\b', r'\1 megabytes', clean)
        clean = re.sub(r'(\d+(?:\.\d+)?)\s*KB\b', r'\1 kilobytes', clean)
        clean = re.sub(r'\betc\.(?!\w)', 'and so on', clean, flags=re.IGNORECASE)
        clean = re.sub(r'\.{2,}', '.', clean)
        clean = re.sub(r'\s+', ' ', clean)
        return clean.strip()

    def _map_to_kokoro_voice(self, voice_id: str) -> str:
        """Map any voice profile or name to a supported Kokoro offline voice."""
        vid = (voice_id or "").strip().lower()
        if vid.startswith(("af_", "am_", "bf_", "bm_")):
            return vid
        male_tokens = {"guy", "prabhat", "ryan", "andrew", "eric", "thomas", "brian", "steffan", "william", "male"}
        if any(tok in vid for tok in male_tokens):
            return "am_adam"
        return "af_sarah"

    async def synthesize(
        self,
        text: str,
        voice: Optional[str] = None,
        locked_provider: Optional[str] = None,
        _state: Optional[Dict[str, str]] = None,
    ) -> Tuple[Optional[np.ndarray], int]:
        """
        Synthesize text to raw audio samples (float32 array) and sample rate.
        Supports Kokoro ONNX, Edge-TTS with dynamic voice, and offline Windows SAPI fallback.
        When `_state` is passed by speak_stream_async, the winning provider is locked for the
        entire utterance so a single reply never switches voices mid-sentence.
        Emits tts_error event to HUD on network/synthesis failure.
        """
        clean_text = self._clean_speech_text(text)
        if not clean_text:
            return None, 24000

        voice_id = voice or self.current_voice or self.default_voice

        # 0. In-Memory LRU + Hash-Based Disk Cache Lookup (< 0.1ms RAM / < 1ms SSD)
        # Keep natural conversational rate (+0% instead of rushed +5%) unless overridden via env
        tts_rate = os.getenv("FRIDAY_TTS_RATE", "+0%").strip() or "+0%"
        tts_pitch = os.getenv("FRIDAY_TTS_PITCH", "+0Hz").strip() or "+0Hz"
        cache_key = hashlib.md5(f"v2::{voice_id}::{self.speed}::{tts_rate}::{tts_pitch}::{clean_text}".encode("utf-8")).hexdigest()
        mem_hit = self._mem_cache.get(cache_key)
        if mem_hit is not None:
            self._mem_cache.move_to_end(cache_key)
            return mem_hit

        cache_file = TTS_CACHE_DIR / f"{cache_key}.npz"
        if cache_file.exists():
            try:
                def _load_disk_cache() -> Tuple[np.ndarray, int]:
                    with np.load(cache_file) as cached:
                        return cached["samples"], int(cached["sample_rate"])
                c_samples, c_rate = await asyncio.to_thread(_load_disk_cache)
                self._mem_cache[cache_key] = (c_samples, c_rate)
                if len(self._mem_cache) > self._mem_cache_max:
                    self._mem_cache.popitem(last=False)
                logger.debug(f"[TTS Cache] Hit for '{clean_text[:30]}' ({cache_key})")
                return c_samples, c_rate
            except Exception as cache_read_err:
                logger.debug(f"[TTS Cache] Read error: {cache_read_err}")

        def _polish_audio(samples: Optional[np.ndarray], sample_rate: int) -> Optional[np.ndarray]:
            """Trim slack MP3 padding, level loudness smoothly, soft-limit peaks, and apply raised-cosine fades."""
            if samples is None or len(samples) == 0:
                return samples
            arr = np.asarray(samples, dtype=np.float32)
            amp = np.abs(arr) if arr.ndim == 1 else np.max(np.abs(arr), axis=1)
            nz = np.where(amp > 0.004)[0]
            if len(nz) > 0:
                pad = int(0.045 * sample_rate)
                start = max(0, int(nz[0]) - pad)
                end = min(len(arr), int(nz[-1]) + pad + 1)
                arr = arr[start:end]

            # Gentle RMS leveling keeps consecutive sentence chunks consistent without boosting noise
            rms = float(np.sqrt(np.mean(arr * arr)))
            if rms > 0.01:
                gain = min(2.0, max(0.75, 0.11 / rms))
                arr = arr * gain

            # Soft-knee limiting above 0.85 prevents digital harshness
            peak = float(np.max(np.abs(arr)))
            if peak > 0.85:
                arr = np.tanh(arr * (0.9 / max(peak, 1e-6))) * 0.92

            fade = min(int(0.012 * sample_rate), len(arr) // 4)
            if fade > 1:
                t = np.linspace(0.0, np.pi, fade, dtype=np.float32)
                ramp = 0.5 * (1.0 - np.cos(t))
                if arr.ndim > 1:
                    ramp = ramp[:, None]
                arr = arr.copy()
                arr[:fade] *= ramp
                arr[-fade:] *= ramp[::-1]
            return arr

        async def _save_cache(samples: Optional[np.ndarray], sample_rate: int) -> Tuple[Optional[np.ndarray], int]:
            if samples is not None and len(samples) > 0:
                samples = _polish_audio(samples, sample_rate)
                self._mem_cache[cache_key] = (samples, sample_rate)
                if len(self._mem_cache) > self._mem_cache_max:
                    self._mem_cache.popitem(last=False)
                try:
                    await asyncio.to_thread(np.savez, cache_file, samples=samples, sample_rate=sample_rate)
                except Exception as cache_write_err:
                    logger.debug(f"[TTS Cache] Write error: {cache_write_err}")
            return samples, sample_rate

        provider = locked_provider or (_state.get("provider") if _state else None)

        # 1. Try local Kokoro-82M if voice_id explicitly specifies a Kokoro voice (or session locked to kokoro)
        if self.kokoro is not None and (provider == "kokoro" or (provider is None and voice_id.startswith(("af_", "am_", "bf_", "bm_")))):
            try:
                loop = asyncio.get_running_loop()
                samples, sample_rate = await loop.run_in_executor(
                    None,
                    lambda: self.kokoro.create(clean_text, voice=self._map_to_kokoro_voice(voice_id), speed=self.speed)
                )
                if samples is not None and len(samples) > 0:
                    if _state is not None:
                        _state["provider"] = "kokoro"
                    return await _save_cache(samples, sample_rate)
            except Exception as e:
                logger.warning(f"Kokoro voice synthesis failed: {e}.")
                if provider == "kokoro":
                    return None, 24000

        # 2. Try Edge-TTS with dynamic voice (retry once on transient blip to keep voice consistent)
        if provider in (None, "edge"):
            import io
            edge_voice = voice_id if "Neural" in voice_id else self.default_voice
            if "Neural" not in edge_voice:
                edge_voice = "en-GB-SoniaNeural"
            last_err = None
            for attempt in range(2):
                try:
                    import edge_tts
                    import soundfile as sf
                    communicate = edge_tts.Communicate(clean_text, edge_voice, rate=tts_rate, pitch=tts_pitch)
                    audio_data = b""
                    async for chunk in communicate.stream():
                        if chunk["type"] == "audio":
                            audio_data += chunk["data"]
                    if audio_data:
                        with io.BytesIO(audio_data) as f:
                            samples, sample_rate = sf.read(f, dtype="float32")
                        if _state is not None:
                            _state["provider"] = "edge"
                        return await _save_cache(samples, sample_rate)
                    last_err = RuntimeError("Edge-TTS returned empty audio stream")
                except Exception as e:
                    last_err = e
                if attempt == 0:
                    await asyncio.sleep(0.18)

            logger.error(f"Edge-TTS synthesis error with voice '{edge_voice}': {last_err}")
            try:
                from backend.server.websocket_manager import ws_manager
                await ws_manager.broadcast("tts_error", {
                    "voice": edge_voice,
                    "error": str(last_err),
                    "offline_fallback": True,
                })
            except Exception:
                pass
            # If the session was already locked to Edge-TTS, do not switch to a different voice mid-utterance.
            if provider == "edge":
                return None, 24000

        # 3. Offline Resilience Fallback: Kokoro (Item 3.3)
        if self.kokoro is not None and provider in (None, "kokoro"):
            offline_voice = self._map_to_kokoro_voice(voice_id)
            try:
                loop = asyncio.get_running_loop()
                samples, sample_rate = await loop.run_in_executor(
                    None,
                    lambda: self.kokoro.create(clean_text, voice=offline_voice, speed=self.speed)
                )
                if samples is not None and len(samples) > 0:
                    if _state is not None:
                        _state["provider"] = "kokoro"
                    logger.info(f"Synthesized offline using Kokoro fallback voice '{offline_voice}'.")
                    return await _save_cache(samples, sample_rate)
            except Exception as k_err:
                logger.warning(f"Kokoro offline fallback failed ({k_err}).")

        # 4. Secondary Offline Resilience Fallback: Windows SAPI (Never cache low-quality SAPI audio)
        if provider in (None, "sapi"):
            sapi_samples, sapi_rate = await self._synthesize_offline_sapi(clean_text)
            if sapi_samples is not None and len(sapi_samples) > 0 and _state is not None:
                _state["provider"] = "sapi"
            return sapi_samples, sapi_rate
        return None, 24000

    def get_cache_stats(self) -> Dict[str, Any]:
        """Return statistics on disk-cached audio snippets."""
        try:
            files = list(TTS_CACHE_DIR.glob("*.npz"))
            total_bytes = sum(f.stat().st_size for f in files)
            return {
                "cached_files": len(files),
                "total_size_mb": round(total_bytes / (1024 * 1024), 2),
                "directory": str(TTS_CACHE_DIR),
            }
        except Exception as e:
            return {"error": str(e), "cached_files": 0}

    def clear_cache(self) -> int:
        """Purge all cached audio snippets from disk."""
        count = 0
        self._mem_cache.clear()
        try:
            for f in TTS_CACHE_DIR.glob("*.npz"):
                f.unlink(missing_ok=True)
                count += 1
        except Exception as e:
            logger.warning(f"Error clearing TTS cache: {e}")
        return count

    async def _synthesize_offline_sapi(self, clean_text: str) -> Tuple[Optional[np.ndarray], int]:
        """Secondary Offline Resilience Fallback: Windows SAPI (Item 3.3)."""
        try:
            import win32com.client
            loop = asyncio.get_running_loop()
            def _sapi_synth():
                speaker = win32com.client.Dispatch("SAPI.SpVoice")
                stream = win32com.client.Dispatch("SAPI.SpMemoryStream")
                stream.Format.Type = 39 # SAFT48kHz16BitMono
                speaker.AudioOutputStream = stream
                speaker.Speak(clean_text)
                raw_bytes = bytes(stream.GetData())
                if raw_bytes:
                    return np.frombuffer(raw_bytes, dtype=np.int16).astype(np.float32) / 32768.0, 48000
                return None, 48000
            samples, sr = await loop.run_in_executor(None, _sapi_synth)
            if samples is not None and len(samples) > 0:
                logger.info("Synthesized offline using Windows SAPI voice fallback.")
                return samples, sr
        except Exception as sapi_err:
            logger.debug(f"Windows SAPI fallback failed: {sapi_err}")
        return None, 24000

    def _split_into_spoken_sentences(self, text: str) -> list:
        """
        Split a block of text into natural, bite-sized spoken sentence chunks
        for ultra-low latency streaming synthesis.
        """
        import re
        clean_text = self._clean_speech_text(text)
        if not clean_text:
            return []

        # Temporarily protect common abbreviations and decimal numbers
        protected = clean_text
        abbreviations = {
            r'\bMr\.': 'Mr_DOT_',
            r'\bMrs\.': 'Mrs_DOT_',
            r'\bMs\.': 'Ms_DOT_',
            r'\bDr\.': 'Dr_DOT_',
            r'\bProf\.': 'Prof_DOT_',
            r'\bvs\.': 'vs_DOT_',
            r'\be\.g\.': 'eg_DOT_',
            r'\bi\.e\.': 'ie_DOT_',
            r'(\d+)\.(\d+)': r'\1_DECIMAL_\2',
        }
        for pattern, repl in abbreviations.items():
            protected = re.sub(pattern, repl, protected, flags=re.IGNORECASE)

        # Split by terminal sentence punctuation [.!?\n] (keep ':' inline so labels flow naturally)
        raw_chunks = re.split(r'(?<=[.!?\n])\s+', protected)

        sentences = []
        for c in raw_chunks:
            # Restore protected dots
            c = c.replace('Mr_DOT_', 'Mr.').replace('Mrs_DOT_', 'Mrs.').replace('Ms_DOT_', 'Ms.')
            c = c.replace('Dr_DOT_', 'Dr.').replace('Prof_DOT_', 'Prof.').replace('vs_DOT_', 'vs.')
            c = c.replace('eg_DOT_', 'e.g.').replace('ie_DOT_', 'i.e.')
            c = re.sub(r'(\d+)_DECIMAL_(\d+)', r'\1.\2', c)
            c = c.strip()
            if not c:
                continue
            sentences.append(c)

        if not sentences:
            return [clean_text]

        # Preserve clear sentence boundaries for expressive inflections & instant first-audio;
        # merge only ultra-short fragments (<= 12 chars, e.g. "Yes." / "Ok.") with the next sentence.
        merged = []
        i = 0
        while i < len(sentences):
            cur = sentences[i]
            if len(cur) <= 12 and i + 1 < len(sentences):
                merged.append(f"{cur} {sentences[i + 1]}")
                i += 2
            else:
                merged.append(cur)
                i += 1

        return merged

    async def speak_stream_async(
        self,
        sentences_or_text,
        voice: Optional[str] = None,
        session: Optional[Any] = None
    ) -> bool:
        """
        Pipelined Real-Time Streaming Speech Playback with Cancellable Sessions:
        Synthesizes and plays sentences chunk-by-chunk with zero initial delay.
        While sentence N is playing out of speakers, sentence N+1 is pre-synthesizing in the background.
        Respects TTSSession cancellation instantly on barge-in.
        """
        import sounddevice as sd
        from backend.server.websocket_manager import ws_manager
        from backend.voice.tts_session import tts_session_manager, TTSSession
        from backend.voice.session import voice_session_manager
        from backend.voice.echo_filter import echo_filter

        if isinstance(sentences_or_text, str):
            full_text = sentences_or_text
            chunks = self._split_into_spoken_sentences(sentences_or_text)
        else:
            chunks = list(sentences_or_text)
            full_text = " ".join(chunks)

        if not chunks:
            return False

        # Register full utterance and chunks in echo filter immediately BEFORE audio begins
        echo_filter.record_speech(full_text)
        for c in chunks:
            echo_filter.record_speech(c)

        # Ensure we have an authoritative TTSSession
        if session is None or not isinstance(session, TTSSession):
            session = await tts_session_manager.create_session(full_text, voice)

        # Retain chunks on session for accurate speech bookmarking and resume
        session.chunks = chunks
        session.total_chunks = len(chunks)

        if session.is_cancelled:
            return False

        self.is_speaking = True
        await voice_session_manager.on_tts_start(session.id, full_text)

        audio_queue: asyncio.Queue = asyncio.Queue(maxsize=3)
        synthesis_done = asyncio.Event()

        # Producer Task: Pre-synthesizes audio chunks concurrently using ONE locked voice/provider per session
        session_voice = voice or self.current_voice or self.default_voice
        session_state: Dict[str, str] = {}

        async def synthesis_producer():
            try:
                for chunk in chunks:
                    if session.is_cancelled or not self.is_speaking:
                        break
                    samples, sample_rate = await self.synthesize(chunk, session_voice, _state=session_state)
                    if samples is not None and len(samples) > 0 and not session.is_cancelled:
                        await audio_queue.put((samples, sample_rate, chunk))
            except Exception as e:
                logger.error(f"[StreamingTTS Producer Error] {e}")
            finally:
                synthesis_done.set()

        producer_task = asyncio.create_task(synthesis_producer())
        session.register_task(producer_task)
        self._active_tasks.append(producer_task)

        # Consumer Loop: Plays audio chunks seamlessly with zero gap
        played_any = False
        stream = None
        current_sr = None
        current_channels = None

        try:
            chunk_idx = 0
            while not session.is_cancelled and self.is_speaking:
                if audio_queue.empty() and synthesis_done.is_set():
                    break

                try:
                    item = await asyncio.wait_for(audio_queue.get(), timeout=0.1)
                except asyncio.TimeoutError:
                    if synthesis_done.is_set() and audio_queue.empty():
                        break
                    continue

                samples, sample_rate, chunk_text = item
                if session.is_cancelled or not self.is_speaking:
                    break

                duration = len(samples) / float(sample_rate)
                played_any = True
                chunk_idx += 1

                session.mark_playing(chunk=chunk_text, chunk_idx=chunk_idx)
                echo_filter.record_speech(chunk_text)

                try:
                    await ws_manager.broadcast("tts_chunk_started", {
                        "session_id": session.id,
                        "chunk_index": chunk_idx,
                        "text": chunk_text,
                        "duration": duration,
                    })
                    await ws_manager.broadcast("tts_start", {
                        "duration": duration,
                        "text": chunk_text,
                        "session_id": session.id,
                    })
                except Exception:
                    pass

                # Maintain persistent stream across sentence chunks to eliminate inter-sentence gaps
                channels = 1 if (hasattr(samples, "ndim") and samples.ndim == 1) else (samples.shape[1] if hasattr(samples, "shape") else 1)
                try:
                    if stream is None or current_sr != sample_rate or current_channels != channels:
                        if stream is not None:
                            try:
                                stream.stop()
                                stream.close()
                            except Exception:
                                pass
                        try:
                            stream = sd.OutputStream(
                                samplerate=sample_rate,
                                channels=channels,
                                dtype="float32"
                            )
                            stream.start()
                            current_sr = sample_rate
                            current_channels = channels
                            session.active_stream = stream
                        except Exception as open_err:
                            logger.warning(f"[StreamingTTS] OutputStream initialization error ({open_err}); attempting audio recovery...")
                            from backend.voice.session import recover_audio_devices
                            recover_audio_devices()
                            try:
                                stream = sd.OutputStream(
                                    samplerate=sample_rate,
                                    channels=channels,
                                    dtype="float32"
                                )
                                stream.start()
                                current_sr = sample_rate
                                current_channels = channels
                                session.active_stream = stream
                            except Exception as re_err:
                                logger.error(f"[StreamingTTS] Secondary OutputStream initialization failed: {re_err}")
                                stream = None

                    if stream is not None:
                        if chunk_idx > 1:
                            # Insert natural ~140ms breathing pause between distinct sentences
                            breath_len = int(sample_rate * 0.14)
                            breath_shape = (breath_len,) if channels == 1 else (breath_len, channels)
                            breath_buf = np.zeros(breath_shape, dtype=np.float32)
                            await asyncio.to_thread(stream.write, breath_buf)
                        blocksize = int(sample_rate * 0.06)
                        for i in range(0, len(samples), blocksize):
                            if session.is_cancelled or not self.is_speaking:
                                break
                            await asyncio.to_thread(stream.write, samples[i:i + blocksize])
                    else:
                        raise RuntimeError("OutputStream unavailable")
                except Exception as stream_err:
                    logger.debug(f"[StreamingTTS] OutputStream error ({stream_err}), using sd.play fallback")
                    try:
                        sd.play(samples, sample_rate)
                        steps = int(duration / 0.03)
                        for _ in range(steps):
                            if session.is_cancelled or not self.is_speaking:
                                sd.stop()
                                break
                            await asyncio.sleep(0.03)
                        sd.stop()
                    except Exception as play_err:
                        logger.warning(f"[StreamingTTS] Audio playback error on device: {play_err}")
                        from backend.voice.session import recover_audio_devices
                        recover_audio_devices()
                        try:
                            await ws_manager.broadcast("tts_error", {
                                "error": f"Audio device error: {play_err}",
                                "text": chunk_text
                            })
                        except Exception:
                            pass

        except Exception as e:
            logger.error(f"[StreamingTTS Consumer Error] {e}")
        finally:
            if stream is not None:
                if not session.is_cancelled and played_any and current_sr:
                    try:
                        tail = np.zeros(int(current_sr * 0.08), dtype=np.float32)
                        await asyncio.to_thread(stream.write, tail)
                        await asyncio.sleep(0.08)
                    except Exception:
                        pass
                try:
                    stream.stop()
                    stream.close()
                except Exception:
                    pass
                if session.active_stream is stream:
                    session.active_stream = None
            session.stop_stream()
            is_active_session = tts_session_manager.get_current_session() is session
            if is_active_session:
                sd.stop()
                self.is_speaking = False
            if producer_task in self._active_tasks:
                self._active_tasks.remove(producer_task)
            if not producer_task.done():
                producer_task.cancel()

            if session.is_cancelled:
                if played_any:
                    echo_filter.record_speech(full_text)
                await ws_manager.broadcast("tts_cancelled", {"session_id": session.id})
                await ws_manager.broadcast("tts_end", {"interrupted": True, "session_id": session.id})
            else:
                session.mark_completed()
                # Refresh spoken history timestamp on playback completion so long (>8s) utterances
                # still protect their final chunks against immediate trailing speaker bleed.
                echo_filter.record_speech(full_text)
                await voice_session_manager.on_tts_finished(session.id)
                await ws_manager.broadcast("tts_finished", {"session_id": session.id})
                await ws_manager.broadcast("tts_end", {"interrupted": False, "session_id": session.id})

        return played_any

    async def speak_async(self, text: str, voice: Optional[str] = None) -> bool:
        """Synthesize and play speech with real-time sentence chunking pipeline."""
        return await self.speak_stream_async(text, voice)

    def speak_sync(self, text: str, voice: Optional[str] = None) -> bool:
        """Synthesize and play speech with real-time sentence pipelining."""
        try:
            self.is_speaking = True
            try:
                loop = asyncio.get_event_loop()
                if loop.is_running():
                    asyncio.create_task(self.speak_stream_async(text, voice))
                    return True
            except RuntimeError:
                pass

            loop = asyncio.new_event_loop()
            res = loop.run_until_complete(self.speak_stream_async(text, voice))
            loop.close()
            return res
        except Exception as e:
            logger.error(f"Error in speak_sync: {e}")
            self.is_speaking = False
        return False

    def interrupt(self, preserve_bookmark: bool = True):
        """Instantly terminates active audio playback and cancels background synthesis queues on Barge-In."""
        try:
            import sounddevice as sd
            from backend.voice.tts_session import tts_session_manager
            self.is_speaking = False
            cur_session = tts_session_manager.get_current_session()
            if cur_session:
                if preserve_bookmark:
                    tts_session_manager.create_bookmark(reason="hardware_interrupt")
                else:
                    tts_session_manager.clear_bookmark()
                cur_session.stop_stream()
            sd.stop()
            tts_session_manager.cancel_all(reason="hardware_interrupt", preserve_bookmark=preserve_bookmark)
            for t in list(self._active_tasks):
                if not t.done():
                    t.cancel()
            self._active_tasks.clear()
            logger.info(f"Barge-In triggered: TTS audio playback interrupted (preserve_bookmark={preserve_bookmark}).")
        except Exception as e:
            logger.debug(f"Error interrupting TTS: {e}")


# Global instance
kokoro_tts = KokoroTTSEngine()
kokoro_tts._active_tasks = []

