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
from backend.utils.voices import VOICE_MALE, VOICE_FEMALE

# Configure logging
logger = logging.getLogger(__name__)

# Constants
CACHE_DIR = os.path.join(os.path.dirname(__file__), "data", "tts_cache")
os.makedirs(CACHE_DIR, exist_ok=True)

# -----------------------------------------------------------------------------
# PIPELINE QUEUES
# -----------------------------------------------------------------------------
# generation_queue receives: (text_chunk, voice, rate, pitch)
_generation_queue = queue.Queue()

# playback_queue receives: (file_path, delete_after_play)
_playback_queue = queue.Queue()

# Control Events
_stop_event = threading.Event()

# -----------------------------------------------------------------------------
# WORKER THREADS
# -----------------------------------------------------------------------------

class GenerationWorker(threading.Thread):
    """
    Worker thread that consumes text from _generation_queue, 
    generates audio using edge-tts, and puts the file path into _playback_queue.
    """
    def __init__(self):
        super().__init__(daemon=True, name="TTS-GenerationWorker")
        self.loop = None

    def run(self):
        # Create a dedicated event loop for this thread
        self.loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.loop)
        
        while not _stop_event.is_set():
            try:
                task = _generation_queue.get(timeout=0.1)
                text, voice, rate, pitch = task
                
                # Check if we should stop processing (if queue was cleared)
                if _stop_event.is_set():
                    _generation_queue.task_done()
                    continue

                if text is None: # Sentinel logic if needed
                    _generation_queue.task_done()
                    continue

                # Generate
                audio_path = self.loop.run_until_complete(
                    self._generate_audio(text, voice, rate, pitch)
                )
                
                # CRITICAL: Check stop event again before queuing for playback
                # This prevents "resuming" if stop was pressed during generation
                if audio_path and not _stop_event.is_set():
                    _playback_queue.put(audio_path)
                
                _generation_queue.task_done()

            except queue.Empty:
                continue
            except Exception as e:
                logger.error(f"Generation worker error: {e}")

    async def _generate_audio(self, text, voice, rate, pitch) -> Optional[str]:
        # Hash for caching
        hash_content = f"{text}_{voice}_{rate}_{pitch}"
        hash_str = hashlib.md5(hash_content.encode()).hexdigest()
        output_file = os.path.join(CACHE_DIR, f"{hash_str}.mp3")

        # Return cached if exists and valid
        if os.path.exists(output_file) and os.path.getsize(output_file) > 0:
            return output_file

        try:
            # Simple communicate call to minimize errors
            communicate = edge_tts.Communicate(text, voice)
            await communicate.save(output_file)
            return output_file
        except Exception as e:
            logger.error(f"TTS Generation failed for '{text[:20]}...': {e}")
            return None


class PlaybackWorker(threading.Thread):
    """
    Worker thread that consumes file paths from _playback_queue and plays them using Pygame.
    """
    def __init__(self):
        super().__init__(daemon=True, name="TTS-PlaybackWorker")
        self.is_playing = False

    def run(self):
        # Initialize mixer
        try:
            pygame.mixer.init()
        except Exception as e:
            logger.error(f"Failed to init pygame mixer: {e}")
            return

        while not _stop_event.is_set():
            try:
                file_path = _playback_queue.get(timeout=0.1)
                
                if _stop_event.is_set():
                    _playback_queue.task_done()
                    continue
                
                if file_path:
                    self._play_file(file_path)
                
                _playback_queue.task_done()

            except queue.Empty:
                continue
            except Exception as e:
                logger.error(f"Playback worker error: {e}")

    def _play_file(self, file_path):
        try:
            pygame.mixer.music.load(file_path)
            pygame.mixer.music.play()
            self.is_playing = True
            
            # Use a tight loop to check for busy or stop signal
            while pygame.mixer.music.get_busy() and not _stop_event.is_set():
                time.sleep(0.05)
                
            self.is_playing = False
            
        except pygame.error as e:
            logger.warning(f"Pygame error handling {file_path}: {e}")
            # Clean up bad file
            if "corrupt" in str(e).lower() or "bad tags" in str(e).lower():
                try: os.remove(file_path)
                except: pass
        except Exception as e:
             logger.error(f"Unexpected playback error: {e}")

# -----------------------------------------------------------------------------
# INITIALIZATION
# -----------------------------------------------------------------------------

_gen_worker = None
_play_worker = None

def _ensure_workers():
    global _gen_worker, _play_worker, _stop_event
    
    if _stop_event.is_set():
        _stop_event.clear()

    if _gen_worker is None or not _gen_worker.is_alive():
        _gen_worker = GenerationWorker()
        _gen_worker.start()
        
    if _play_worker is None or not _play_worker.is_alive():
        _play_worker = PlaybackWorker()
        _play_worker.start()

# -----------------------------------------------------------------------------
# UTILITIES
# -----------------------------------------------------------------------------

def split_into_sentences(text):
    """
    Splits text into sentences to allow for chunked processing.
    Handles standard punctuation (. ! ?) and newlines.
    """
    chunks = re.split(r'([.!?]+[\s\n]+)', text)
    
    sentences = []
    current_sent = ""
    
    for chunk in chunks:
        current_sent += chunk
        if re.search(r'[.!?]+[\s\n]*$', chunk):
            if current_sent.strip():
                sentences.append(current_sent.strip())
            current_sent = ""
            
    if current_sent.strip():
        sentences.append(current_sent.strip())
        
    return sentences


def clean_for_tts(text: str) -> str:
    """
    Strip markdown and other non-speech symbols so the TTS engine
    pronounces only natural-language words.

    Handles:
    - **bold**, *italic*, ***bold-italic***
    - # headings
    - `inline code` and ```code blocks```
    - [link text](url)
    - Bullet list markers (-, *, •)
    - Leading/trailing whitespace per line
    """
    # Remove fenced code blocks first (``` ... ```)
    text = re.sub(r'```[\s\S]*?```', '', text)
    # Remove inline code (`...`)
    text = re.sub(r'`[^`]*`', '', text)
    # Remove markdown links — keep the display text, drop the URL
    text = re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', text)
    # Remove bold/italic markers (*** ** * ___ __ _)
    text = re.sub(r'(\*{1,3}|_{1,3})', '', text)
    # Remove heading markers (# ## ###)
    text = re.sub(r'^#+\s*', '', text, flags=re.MULTILINE)
    # Remove bullet list markers at the start of a line
    text = re.sub(r'^\s*[-*•]\s+', '', text, flags=re.MULTILINE)
    # Remove bare URLs
    text = re.sub(r'https?://\S+', '', text)
    # Collapse multiple spaces / blank lines
    text = re.sub(r'[ \t]{2,}', ' ', text)
    text = re.sub(r'\n{2,}', '\n', text)
    return text.strip()

def stop():
    """Stops current playback and clears queues."""
    global _stop_event
    logger.info("Triggering STOP event...")
    
    # 1. Signal workers to stop
    _stop_event.set()
    
    # 2. Stop Audio Immediately
    try:
        if pygame.mixer.get_init():
            pygame.mixer.music.stop()
            # Unload music to free file lock if possible
            pygame.mixer.music.unload() 
    except Exception as e:
        logger.error(f"Error stopping mixer: {e}")

    # 3. Purge Queues (Drain them)
    try:
        while not _generation_queue.empty():
            try: _generation_queue.get_nowait(); _generation_queue.task_done()
            except: pass
            
        while not _playback_queue.empty():
            try: _playback_queue.get_nowait(); _playback_queue.task_done()
            except: pass
    except Exception as e:
        logger.error(f"Error clearing queues: {e}")
        
    # 4. Give a moment for threads to see the event, then reset
    # We don't want to clear the event too fast or they might miss it in their loop
    # But for the new task we need a clear event.
    
    # Let's rely on the workers checking _stop_event at start of their loops
    # warning: if we clear it too soon, they resume.
    
    # Better strategy: We leave _stop_event SET until specific new speak call clears it.
    # But speak() calls _ensure_workers which clears it.
    time.sleep(0.2)
    
    # We DO NOT clear the event here immediately, we let the next speak() call do it.
    # This ensures ongoing threads definitely stop.

# -----------------------------------------------------------------------------
# PUBLIC API
# -----------------------------------------------------------------------------

def speak(text, gender="male", voice=None, block=True):
    """
    Main entry point for TTS.
    
    Args:
        text (str): Parsing big text into sentences for pipeline processing.
        gender (str): "male" or "female".
        voice (str): Overrides gender.
        block (bool): If True, waits until ALL text has been spoken.
    """
    _ensure_workers()
    
    # Strip markdown so the TTS engine never sees **, *, #, -, etc.
    text = clean_for_tts(text)
    if not text:
        return

    # Determine voice
    selected_voice = voice
    if not selected_voice:
        selected_voice = VOICE_FEMALE if gender.lower() == "female" else VOICE_MALE

    # Split text into manageable chunks
    sentences = split_into_sentences(text)
    if not sentences:
        return

    # Add to generation queue
    for sent in sentences:
        _generation_queue.put((sent, selected_voice, "+0%", "+0Hz"))

    # If blocking, we need to wait until both queues are empty
    if block:
        _generation_queue.join() # Wait for generation to finish
        _playback_queue.join()   # Wait for playback to finish

# -----------------------------------------------------------------------------
# TEST
# -----------------------------------------------------------------------------
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    print("Testing Pipeline TTS...")
    
    long_text = (
        "Hello there! This is a test of the new pipeline system. "
        "I am splitting this big paragraph into smaller chunks. "
        "This means I can start speaking the first sentence while generating the next one. "
        "Ideally, this results in much lower latency for long responses."
    )
    
    start_time = time.time()
    speak(long_text, gender="female")
    end_time = time.time()
    
    print(f"\nTotal time: {end_time - start_time:.2f}s")
