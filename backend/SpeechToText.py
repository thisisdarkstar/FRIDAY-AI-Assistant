"""
Real-time Speech-to-Text Transcription using Faster-Whisper

This module provides real-time audio transcription capabilities using the faster-whisper
library with continuous audio streaming and processing. It implements a multi-threaded
architecture to separate audio recording from transcription for optimal performance.

Key Features:
    - Real-time audio recording from microphone
    - Voice Activity Detection (VAD) to filter out silence
    - Multi-threaded processing for better performance
    - Configurable audio parameters and model settings
    - Graceful shutdown handling
    - Comprehensive logging system

Dependencies:
    - faster-whisper: Whisper model implementation for transcription
    - sounddevice: Audio input/output handling
    - numpy: Numerical operations for audio processing
    - torch: CUDA support for GPU acceleration
    - webrtcvad: Voice Activity Detection

Usage:
    python SpeechToText.py
    
Controls:
    - Press Ctrl+C to stop transcription gracefully
    - Logs are automatically saved to 'backend/logs/speech_to_text.log'

Performance Notes:
    - Recommended for systems with at least 4GB VRAM when using GPU
    - CPU fallback is available but slower
    - Memory usage can be adjusted via COMPUTE_TYPE parameter
"""

from faster_whisper import WhisperModel
import sounddevice as sd
import numpy as np
import queue
import threading
import sys
import signal
import logging
import os
import warnings
warnings.filterwarnings("ignore", category=UserWarning, module="webrtcvad")
import webrtcvad
import collections

# Configure logging system
# Creates a dedicated logs directory in the backend folder
log_dir = os.path.join(os.path.dirname(__file__), 'logs')
os.makedirs(log_dir, exist_ok=True)
log_file = os.path.join(log_dir, 'speech_to_text.log')

# Set up file-based logging with timestamp and log levels
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    filename=log_file,
    filemode='a'  # Append mode to preserve previous logs
)
logger = logging.getLogger(__name__)

# =============================================================================
# CONFIGURATION PARAMETERS
# =============================================================================

# Whisper Model Configuration
MODEL_SIZE = "small"  # Optimized for speed. Options: tiny.en, base.en, small.en, medium.en, large-v3
                        # "base.en" is significantly faster than "small" with good English accuracy
DEVICE = "cuda"       # Options: "cuda" (GPU), "cpu" (CPU fallback)
COMPUTE_TYPE = "float16"  # Options: "float16" (GPU), "int8" (CPU), "int8_float16" (auto)

# Audio Recording Parameters
SAMPLERATE = 16000    # Whisper's expected sample rate (Hz)
BLOCK_DURATION = 0.03 # Audio block duration for VAD processing (seconds)
CHUNK_DURATION = 3    # Transcription chunk duration (seconds)
CHANNELS = 1          # Mono audio input

# Voice Activity Detection (VAD) Parameters
VAD_AGGRESSIVENESS = 3      # Range: 0-3 (3=most aggressive against noise)
SILENCE_THRESHOLD_MS = 500  # Silence duration to trigger transcription (milliseconds)
MIN_RECORDING_MS = 1000     # Minimum recording duration (milliseconds) before transcribing

# =============================================================================
# DERIVED CONSTANTS
# =============================================================================
# These are calculated from the configuration parameters above
# These are calculated from the configuration parameters above
FRAMES_PER_BLOCK = int(SAMPLERATE * BLOCK_DURATION)  # Samples per VAD block
SILENCE_THRESHOLD_FRAMES = int(SILENCE_THRESHOLD_MS / (BLOCK_DURATION * 1000))

# =============================================================================
# GLOBAL VARIABLES AND INITIALIZATION
# =============================================================================

# Thread-safe audio processing queue
audio_queue = queue.Queue()

# Buffer to accumulate audio data before transcription
audio_buffer = []

# Control flag for graceful shutdown
transcription_active = True

# Audio stream reference (used for cleanup)
audio_stream = None

# Initialize WebRTC Voice Activity Detector
vad = webrtcvad.Vad(VAD_AGGRESSIVENESS)

# =============================================================================
# WHISPER MODEL INITIALIZATION
# =============================================================================
# Load the Whisper model with specified configuration
try:
    model = WhisperModel(MODEL_SIZE, device=DEVICE, compute_type=COMPUTE_TYPE)
    logger.info(f"Successfully loaded Whisper model: {MODEL_SIZE} on {DEVICE}")
    logger.info(f"Model compute type: {COMPUTE_TYPE}")
except Exception as e:
    logger.error(f"Failed to load Whisper model: {e}")
    logger.error("Please check your CUDA installation and available VRAM")
    sys.exit(1)

def audio_callback(indata, frames, time, status):
    """
    Audio stream callback function for processing incoming audio data.
    
    This function is called automatically by the sounddevice library whenever
    new audio data is available from the microphone. It puts the audio data
    into a thread-safe queue for processing by the transcriber thread.
    
    Args:
        indata (numpy.ndarray): Input audio data from the microphone
        frames (int): Number of audio frames in the data
        time (CData): Timestamp information from the audio stream
        status (str): Status flags from the audio stream (e.g., overflow, underflow)
        
    Note:
        The function only processes audio when transcription_active is True
        to ensure graceful shutdown behavior.
    """
    if status:
        logger.warning(f"Audio stream status: {status}")
    
    if transcription_active:
        try:
            audio_queue.put(indata.copy())
        except Exception as e:
            logger.error(f"Error putting audio data in queue: {e}")

def recorder():
    """
    Continuous audio recording thread function.
    
    This function runs in a separate daemon thread and continuously records
    audio from the microphone using the sounddevice library. It sets up an
    input stream with the configured audio parameters and calls the audio_callback
    function whenever new audio data is available.
    
    The function runs in an infinite loop until transcription_active is set
    to False (typically during shutdown). It uses sd.sleep(100) to prevent
    excessive CPU usage while waiting for audio data.
    
    Thread Safety:
        This function runs in a daemon thread and communicates with the main
        thread through the audio_queue and transcription_active flag.
        
    Error Handling:
        Any exceptions during audio recording are logged and trigger a
        graceful shutdown by setting transcription_active to False.
    """
    global transcription_active
    try:
        with sd.InputStream(
            samplerate=SAMPLERATE, 
            channels=CHANNELS, 
            callback=audio_callback,
            blocksize=FRAMES_PER_BLOCK
        ):
            logger.info("Audio recording started...")
            while transcription_active:
                sd.sleep(100)
    except Exception as e:
        logger.error(f"Error in audio recorder: {e}")
        transcription_active = False

def transcriber():
    """
    Main transcription processing function using Dynamic VAD.
    
    This function implements an intelligent buffering system that detects 
    speech segments dynamically. Instead of fixed chunks, it continuously
    monitors audio for speech and triggers transcription only when a 
    phrase is complete (detected by silence).
    
    Features:
        - Rolling pre-speech buffer (prevents cutting off start of words)
        - Dynamic end-of-speech detection (transcribes after silence)
        - Real-time VAD filtering
    
    Processing:
        1. Reads 30ms audio blocks
        2. Checks VAD (Voice Activity Detection)
        3. Accumulates speech blocks
        4. Triggers Whisper transcription after silence threshold
    """
    global transcription_active
    
    logger.info("Transcription started. Speak into your microphone...")
    
    # Ring buffer to keep recent audio (prevents cutting off start of speech)
    # Buffering 300ms of audio
    PRE_BUFFER_DURATION = 0.3 
    pre_buffer_size = int(PRE_BUFFER_DURATION / BLOCK_DURATION)
    pre_speech_buffer = collections.deque(maxlen=pre_buffer_size)
    
    current_speech_frames = []
    silence_counter = 0
    is_speaking = False
    
    try:
        while transcription_active:
            try:
                # Get audio block from queue with timeout
                # Reduced timeout for faster shutdown response
                block = audio_queue.get(timeout=0.1)
                
                # Check if block contains speech (VAD)
                # Convert to 16-bit PCM for WebRTC VAD
                # We need to ensure values are clipped between -1 and 1 before conversion
                # to avoid wrap-around distortion
                block_int16 = (np.clip(block, -1, 1) * 32767).astype(np.int16).tobytes()
                
                is_speech_frame = False
                try:
                    is_speech_frame = vad.is_speech(block_int16, SAMPLERATE)
                except Exception as e:
                    # If VAD fails, assume speech to be safe, or silence? 
                    # Usually fails on bad block size, but we are fixed.
                    pass

                if is_speech_frame:
                    if not is_speaking:
                        # Transition from Silence -> Speech
                        is_speaking = True
                        logger.debug("Speech detected...")
                        # Add the pre-speech buffer to capture the start
                        current_speech_frames.extend(pre_speech_buffer)
                        pre_speech_buffer.clear()
                    
                    # We are speaking, add block and reset silence
                    current_speech_frames.append(block)
                    silence_counter = 0
                    
                else: # Silence frame
                    if is_speaking:
                        # We are currently in a speech segment, but this frame is silent
                        current_speech_frames.append(block)
                        silence_counter += 1
                        
                        # Check if silence has persisted long enough to end the phrase
                        if silence_counter > SILENCE_THRESHOLD_FRAMES:
                            # Phrase complete! Transcribe it.
                            is_speaking = False
                            
                            # Only transcribe if we have enough audio (ignore very short blips)
                            duration_ms = (len(current_speech_frames) * BLOCK_DURATION * 1000)
                            if duration_ms > MIN_RECORDING_MS / 2: # Reduce checking threshold slightly
                                
                                logger.debug(f"Transcribing phrase ({len(current_speech_frames)} blocks)...")
                                
                                # Concatenate and prepare audio
                                audio_data = np.concatenate(current_speech_frames).flatten().astype(np.float32)
                                
                                try:
                                    # Run Whisper inference
                                    # condition_on_previous_text=False makes it faster and less prone to looping
                                    segments, info = model.transcribe(
                                        audio_data,
                                        language="en",
                                        beam_size=1, 
                                        condition_on_previous_text=False,
                                        initial_prompt=None
                                    )
                                    
                                    for segment in segments:
                                        text = segment.text.strip()
                                        if text:
                                            print(f"{text}")
                                            
                                except Exception as e:
                                    logger.error(f"Whisper inference error: {e}")
                            
                            # Reset buffers
                            current_speech_frames = []
                            silence_counter = 0
                            
                    else:
                        # We are silent and not in a speech segment
                        # Add to ring buffer to keep context
                        pre_speech_buffer.append(block)
                        
            except queue.Empty:
                continue
            except Exception as e:
                logger.error(f"Error in transcription loop: {e}")
                
    except KeyboardInterrupt:
        logger.info("Transcription stopped by user.")
    finally:
        transcription_active = False
                
def signal_handler(sig, frame):
    """
    Signal handler for graceful shutdown on Ctrl+C (SIGINT).
    """
    global transcription_active
    logger.info("\nSTOP command received. Shutting down...")
    transcription_active = False


def main():
    """
    Main entry point for the real-time speech-to-text transcription application.
    
    This function orchestrates the entire transcription process:
        1. Sets up signal handlers for graceful shutdown
        2. Displays startup information to the user
        3. Starts the audio recorder thread
        4. Begins transcription processing in the main thread
        5. Handles cleanup and shutdown procedures
    
    Architecture:
        - Main thread: Handles transcription and user interface
        - Recorder thread: Handles continuous audio recording
        - Audio queue: Thread-safe communication between threads
        
    User Interface:
        - Displays startup messages and instructions
        - Shows real-time transcription results
        - Handles Ctrl+C for graceful shutdown
        
    Error Handling:
        - Fatal errors are logged and trigger shutdown
        - Ensures proper cleanup of threads and resources
        - Waits for recorder thread to finish before complete shutdown
    """
    # Set up signal handler for graceful shutdown
    signal.signal(signal.SIGINT, signal_handler)
    
    # Display startup information and instructions
    print("Real-time Speech-to-Text Transcription")
    print("=====================================")
    print(f"Model: {MODEL_SIZE} | Device: {DEVICE} | Compute: {COMPUTE_TYPE}")
    print(f"Audio: {SAMPLERATE}Hz | Buffer Logic: Dynamic VAD")
    print(f"VAD Aggressiveness: {VAD_AGGRESSIVENESS} | Silence Threshold: {SILENCE_THRESHOLD_MS}ms")
    print("\nInstructions:")
    print("- Speak clearly into your microphone")
    print("- Transcription will appear after you pause speaking")
    print("- Press Ctrl+C to stop gracefully")
    print(f"- Logs saved to: {log_file}")
    print()
    
    logger.info("Starting real-time speech-to-text transcription")
    logger.info(f"Configuration: Model={MODEL_SIZE}, Device={DEVICE}, Compute={COMPUTE_TYPE}")
    
    # Start the recorder thread
    recorder_thread = threading.Thread(target=recorder, daemon=True)
    recorder_thread.start()
    
    try:
        # Start transcription in main thread
        transcriber()
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        transcription_active = False
    finally:
        # Wait for recorder thread to finish
        if recorder_thread.is_alive():
            recorder_thread.join(timeout=1.0)
        logger.info("Application shutdown complete.")


if __name__ == "__main__":
    main()