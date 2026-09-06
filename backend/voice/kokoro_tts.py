"""
FRIDAY Offline Neural Text-to-Speech Engine
Powered by Kokoro-82M ONNX Runtime with Edge-TTS Fallback & Instant Barge-In Cancellation.
"""

import asyncio
import logging
import os
import re
from pathlib import Path
from typing import Any, Optional, Tuple
import numpy as np

logger = logging.getLogger(__name__)


AVAILABLE_VOICES = [
    # Indian English Voices
    {"id": "en-IN-NeerjaExpressiveNeural", "name": "Neerja (Expressive)", "gender": "Female", "locale": "en-IN", "category": "Indian English", "description": "Expressive & Natural Indian English"},
    {"id": "en-IN-NeerjaNeural", "name": "Neerja", "gender": "Female", "locale": "en-IN", "category": "Indian English", "description": "Crisp Indian English Voice"},
    {"id": "en-IN-PrabhatNeural", "name": "Prabhat", "gender": "Male", "locale": "en-IN", "category": "Indian English", "description": "Natural Indian English Male Voice"},
    
    # US English Voices
    {"id": "en-US-AriaNeural", "name": "Aria (Default)", "gender": "Female", "locale": "en-US", "category": "US English", "description": "Flagship Expressive AI Assistant"},
    {"id": "en-US-JennyNeural", "name": "Jenny", "gender": "Female", "locale": "en-US", "category": "US English", "description": "Warm Conversational Assistant"},
    {"id": "en-US-GuyNeural", "name": "Guy", "gender": "Male", "locale": "en-US", "category": "US English", "description": "Natural & Calm Male Voice"},
    {"id": "en-US-AvaNeural", "name": "Ava", "gender": "Female", "locale": "en-US", "category": "US English", "description": "Modern Synthetic Voice"},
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
        speed: float = 1.05
    ):
        self.model_path = model_path or "data/models/kokoro-v0_19.onnx"
        self.voices_path = voices_path or "data/models/voices.bin"
        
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
            name_clean = v["name"].lower().replace("(", "").replace(")", "").replace("default", "").strip()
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

        # 4. Strip common text-based emoticons (:), :-), :D, <3, etc.)
        clean = re.sub(r'(?:[:=;8][\-]?[)D(\]pP3/\\*@|oO])|(?:<3+)|(?:\^_\^)', '', clean)

        # 5. Simplify spoken URLs so TTS does not pronounce "h-t-t-p-s colon slash slash"
        clean = re.sub(r'https?://(?:www\.)?youtube\.com[^\s]*', 'YouTube', clean, flags=re.IGNORECASE)
        clean = re.sub(r'https?://(?:www\.)?google\.com[^\s]*', 'Google', clean, flags=re.IGNORECASE)
        clean = re.sub(r'https?://(?:www\.)?github\.com[^\s]*', 'GitHub', clean, flags=re.IGNORECASE)
        clean = re.sub(r'https?://(?:www\.)?reddit\.com[^\s]*', 'Reddit', clean, flags=re.IGNORECASE)
        clean = re.sub(r'https?://(?:www\.)?([a-zA-Z0-9_-]+)\.[a-z]{2,}[^\s]*', r'\1', clean, flags=re.IGNORECASE)

        # 6. Strip robotic function explanations
        clean = re.sub(r'The function [`\'"]?([a-zA-Z0-9_-]+)[`\'"]? was called with.*?(It successfully launched|The target URL).*?\.', r'Opening \1 for you.', clean, flags=re.IGNORECASE | re.DOTALL)
        clean = re.sub(r'The function [`\'"]?([a-zA-Z0-9_-]+)[`\'"]? was called.*?\.', '', clean, flags=re.IGNORECASE)

        # 7. Clean markdown characters and normalize spacing
        clean = clean.replace("`", "").replace("*", "").replace("#", "")
        clean = re.sub(r'\s+', ' ', clean)
        return clean.strip()

    async def synthesize(self, text: str, voice: Optional[str] = None) -> Tuple[Optional[np.ndarray], int]:
        """
        Synthesize text to raw audio samples (float32 array) and sample rate.
        """
        clean_text = self._clean_speech_text(text)
        if not clean_text:
            return None, 24000

        voice_id = voice or self.current_voice or self.default_voice

        # 1. Try local Kokoro-82M if it matches Kokoro voice patterns (e.g. af_sarah, am_adam)
        if self.kokoro is not None and (voice_id.startswith("af_") or voice_id.startswith("am_") or voice_id.startswith("bf_") or voice_id.startswith("bm_")):
            try:
                loop = asyncio.get_running_loop()
                samples, sample_rate = await loop.run_in_executor(
                    None,
                    lambda: self.kokoro.create(clean_text, voice=voice_id, speed=self.speed)
                )
                return samples, sample_rate
            except Exception as e:
                logger.warning(f"Kokoro synthesis failed: {e}. Falling back to Edge-TTS.")

        # 2. Fallback to Edge-TTS with dynamic voice
        try:
            import edge_tts
            import io
            import soundfile as sf
            
            # Map Kokoro voice names to high-quality Edge-TTS if needed
            edge_voice = voice_id if "Neural" in voice_id else "en-US-AriaNeural"
            
            communicate = edge_tts.Communicate(clean_text, edge_voice)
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
            logger.error(f"Edge-TTS synthesis error with voice '{voice_id}': {e}")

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

        # Split by terminal punctuation and newlines: [.!?:\n]
        raw_chunks = re.split(r'(?<=[.!?:\n])\s+', protected)
        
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

            # If a single sentence is exceptionally long (>20 words), split on semicolon or comma for faster TTFT
            if len(c.split()) > 20 and ',' in c:
                sub_parts = re.split(r'(?<=[,;])\s+', c)
                for sp in sub_parts:
                    sp = sp.strip()
                    if sp:
                        sentences.append(sp)
            else:
                sentences.append(c)

        return sentences if sentences else [clean_text]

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

        if session.is_cancelled:
            return False

        self.is_speaking = True
        await voice_session_manager.on_tts_start(session.id, full_text)

        audio_queue: asyncio.Queue = asyncio.Queue(maxsize=3)
        synthesis_done = asyncio.Event()

        # Producer Task: Pre-synthesizes audio chunks concurrently
        async def synthesis_producer():
            try:
                for chunk in chunks:
                    if session.is_cancelled or not self.is_speaking:
                        break
                    samples, sample_rate = await self.synthesize(chunk, voice)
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

                sd.play(samples, sample_rate)

                # Monitor playback in 30ms slices while checking session cancellation
                steps = int(duration / 0.03)
                for _ in range(steps):
                    if session.is_cancelled or not self.is_speaking:
                        sd.stop()
                        break
                    await asyncio.sleep(0.03)
                sd.stop()

        except Exception as e:
            logger.error(f"[StreamingTTS Consumer Error] {e}")
        finally:
            sd.stop()
            self.is_speaking = False
            if producer_task in self._active_tasks:
                self._active_tasks.remove(producer_task)
            if not producer_task.done():
                producer_task.cancel()

            if session.is_cancelled:
                await ws_manager.broadcast("tts_cancelled", {"session_id": session.id})
                await ws_manager.broadcast("tts_end", {"interrupted": True, "session_id": session.id})
            else:
                session.mark_completed()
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

    def interrupt(self):
        """Instantly terminates active audio playback and cancels background synthesis queues on Barge-In."""
        try:
            import sounddevice as sd
            from backend.voice.tts_session import tts_session_manager
            self.is_speaking = False
            sd.stop()
            tts_session_manager.cancel_all(reason="hardware_interrupt")
            for t in list(self._active_tasks):
                if not t.done():
                    t.cancel()
            self._active_tasks.clear()
            logger.info("Barge-In triggered: TTS audio playback interrupted and synthesis queues purged instantly.")
        except Exception as e:
            logger.debug(f"Error interrupting TTS: {e}")


# Global instance
kokoro_tts = KokoroTTSEngine()
kokoro_tts._active_tasks = []

