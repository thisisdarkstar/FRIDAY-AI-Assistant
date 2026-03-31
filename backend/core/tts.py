"""
Text to Speech Module using Edge-TTS

Provides natural voice output with caching and async support.
"""

import asyncio
import edge_tts
import pygame
import os
import logging
import hashlib
import threading
import queue
import re
import time
from typing import Optional

logger = logging.getLogger(__name__)

CACHE_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "tts_cache")
os.makedirs(CACHE_DIR, exist_ok=True)

from backend.utils.voices import VOICE_MALE, VOICE_FEMALE

_generation_queue = queue.Queue()
_playback_queue = queue.Queue()
_stop_event = threading.Event()


class GenerationWorker(threading.Thread):
    def __init__(self):
        super().__init__(daemon=True, name="TTS-Generator")
        self.loop = None

    def run(self):
        self.loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.loop)
        
        while not _stop_event.is_set():
            try:
                task = _generation_queue.get(timeout=0.1)
                text, voice, rate, pitch = task
                
                if _stop_event.is_set():
                    continue

                audio_path = self.loop.run_until_complete(
                    self._generate_audio(text, voice, rate, pitch)
                )
                
                if audio_path and not _stop_event.is_set():
                    _playback_queue.put(audio_path)
                
                _generation_queue.task_done()
            except queue.Empty:
                continue
            except Exception as e:
                logger.error(f"Generation error: {e}")

    async def _generate_audio(self, text, voice, rate, pitch) -> Optional[str]:
        hash_str = hashlib.md5(f"{text}_{voice}_{rate}_{pitch}".encode()).hexdigest()
        output_file = os.path.join(CACHE_DIR, f"{hash_str}.mp3")

        if os.path.exists(output_file) and os.path.getsize(output_file) > 0:
            return output_file

        try:
            communicate = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
            await communicate.save(output_file)
            return output_file
        except Exception as e:
            logger.error(f"TTS error: {e}")
            return None


class PlaybackWorker(threading.Thread):
    def __init__(self):
        super().__init__(daemon=True, name="TTS-Player")
        self._init_mixer()

    def _init_mixer(self):
        import os
        os.environ['SDL_AUDIODRIVER'] = 'wasapi'
        
        try:
            pygame.mixer.pre_init(22050, -16, 2, 512)
            pygame.init()
            pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
        except pygame.error as e:
            logger.warning(f"Mixer init failed (wasapi): {e}")
            os.environ['SDL_AUDIODRIVER'] = 'directsound'
            try:
                pygame.init()
                pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
            except pygame.error as e2:
                logger.warning(f"Mixer fallback also failed: {e2}")
                try:
                    pygame.init()
                    pygame.mixer.init(frequency=22050, size=-16, channels=2)
                except pygame.error as e3:
                    logger.error(f"All mixer options failed: {e3}")

    def run(self):
        while not _stop_event.is_set():
            try:
                file_path = _playback_queue.get(timeout=0.1)
                
                if _stop_event.is_set():
                    continue
                
                if file_path:
                    self._play_file(file_path)
                
                _playback_queue.task_done()
            except queue.Empty:
                continue

    def _play_file(self, file_path):
        try:
            if not pygame.mixer.get_init():
                import os
                os.environ['SDL_AUDIODRIVER'] = 'wasapi'
                pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
            
            pygame.mixer.music.load(file_path)
            pygame.mixer.music.play()
            
            while pygame.mixer.music.get_busy() and not _stop_event.is_set():
                time.sleep(0.01)
                
        except Exception as e:
            logger.error(f"Playback error: {e}")


_gen_worker = None
_play_worker = None


def _ensure_workers():
    global _gen_worker, _play_worker
    
    if _stop_event.is_set():
        _stop_event.clear()

    if _gen_worker is None or not _gen_worker.is_alive():
        _gen_worker = GenerationWorker()
        _gen_worker.start()
        
    if _play_worker is None or not _play_worker.is_alive():
        _play_worker = PlaybackWorker()
        _play_worker.start()


def split_into_sentences(text: str) -> list:
    chunks = re.split(r'([.!?]+[\s\n]+)', text)
    sentences = []
    current = ""
    
    for chunk in chunks:
        current += chunk
        if re.search(r'[.!?]+[\s\n]*$', chunk):
            if current.strip():
                sentences.append(current.strip())
            current = ""
    
    if current.strip():
        sentences.append(current.strip())
    return sentences


def clean_for_tts(text: str) -> str:
    text = re.sub(r'```[\s\S]*?```', '', text)
    text = re.sub(r'`[^`]*`', '', text)
    text = re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', text)
    text = re.sub(r'(\*{1,3}|_{1,3})', '', text)
    text = re.sub(r'^#+\s*', '', text, flags=re.MULTILINE)
    text = re.sub(r'^\s*[-*•]\s+', '', text, flags=re.MULTILINE)
    text = re.sub(r'https?://\S+', '', text)
    text = re.sub(r'[ \t]{2,}', ' ', text)
    text = re.sub(r'\n{2,}', '\n', text)
    return text.strip()


def stop():
    global _stop_event
    logger.info("TTS stop triggered")
    _stop_event.set()
    
    try:
        if pygame.mixer.get_init():
            pygame.mixer.music.stop()
            pygame.mixer.music.unload()
    except:
        pass
    
    try:
        while not _generation_queue.empty():
            try: _generation_queue.get_nowait(); _generation_queue.task_done()
            except: pass
        while not _playback_queue.empty():
            try: _playback_queue.get_nowait(); _playback_queue.task_done()
            except: pass
    except:
        pass


def speak(text: str, gender: str = "female", voice: str = None, block: bool = False):
    """Main TTS entry point with pipelined generation and playback."""
    _ensure_workers()
    
    text = clean_for_tts(text)
    if not text:
        return

    selected_voice = voice or (VOICE_FEMALE if gender.lower() == "female" else VOICE_MALE)
    
    sentences = split_into_sentences(text)
    if not sentences:
        return

    # Generate and queue each sentence for immediate playback
    for sent in sentences:
        if not sent.strip():
            continue
        _generation_queue.put((sent, selected_voice, "+10%", "+0Hz"))

    if block:
        # Wait for all audio to be generated
        _generation_queue.join()
        # Playback happens in parallel via PlaybackWorker


if __name__ == "__main__":
    speak("Hello Boss! All systems online.")
