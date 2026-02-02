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
MODEL_SIZE = "small"  # Options: tiny, base, small, medium, large-v3-turbo, turbo
                        # "small" provides good balance of speed and accuracy for 4GB VRAM
DEVICE = "cuda"       # Options: "cuda" (GPU), "cpu" (CPU fallback)
COMPUTE_TYPE = "float16"  # Options: "float16" (GPU), "int8_float16" (memory efficient)

# Audio Recording Parameters
SAMPLERATE = 16000    # Whisper's expected sample rate (Hz)
BLOCK_DURATION = 0.03 # Audio block duration for VAD processing (seconds)
CHUNK_DURATION = 3    # Transcription chunk duration (seconds)
CHANNELS = 1          # Mono audio input

# Voice Activity Detection (VAD) Parameters
VAD_AGGRESSIVENESS = 2  # Range: 0-3 (0=least aggressive, 3=most aggressive)
SPEECH_THRESHOLD = 0.2 # Minimum ratio of speech frames to consider as speech
                          # Lower values make it more sensitive to speech

# =============================================================================
# DERIVED CONSTANTS
# =============================================================================
# These are calculated from the configuration parameters above
FRAMES_PER_BLOCK = int(SAMPLERATE * BLOCK_DURATION)  # Samples per VAD block
FRAMES_PER_CHUNK = int(SAMPLERATE * CHUNK_DURATION)  # Samples per transcription chunk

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

def is_speech(audio_data):
    """
    Detect speech activity in audio data using WebRTC Voice Activity Detection.
    
    This function processes audio data to determine if it contains speech,
    helping to filter out silence and background noise before transcription.
    It uses the WebRTC VAD algorithm which is optimized for real-time speech detection.
    
    Processing Steps:
        1. Convert floating-point audio to 16-bit PCM format (required by VAD)
        2. Split audio into 30ms frames (480 samples at 16kHz)
        3. Apply VAD to each frame
        4. Calculate the ratio of speech frames to total frames
        5. Compare against SPEECH_THRESHOLD to make final decision
    
    Args:
        audio_data (numpy.ndarray): Audio data as float32 array, expected to be
                                  flattened and normalized between -1.0 and 1.0
                                  
    Returns:
        bool: True if speech is detected (ratio >= SPEECH_THRESHOLD),
              False otherwise
              
    Note:
        The function is designed to be robust against audio processing errors
        and returns False if any exception occurs during VAD processing.
    """
    try:
        # Convert to 16-bit PCM for VAD
        audio_int16 = (audio_data * 32767).astype(np.int16)
        
        # Split into 30ms frames (480 samples at 16kHz)
        frame_length = int(SAMPLERATE * 0.03)
        frames = []
        
        for i in range(0, len(audio_int16), frame_length):
            if i + frame_length <= len(audio_int16):
                frame = audio_int16[i:i + frame_length]
                frames.append(frame.tobytes())
        
        if not frames:
            return False
            
        # Count speech frames
        speech_frames = 0
        for frame in frames:
            if vad.is_speech(frame, SAMPLERATE):
                speech_frames += 1
        
        # Calculate speech ratio
        speech_ratio = speech_frames / len(frames)
        return speech_ratio >= SPEECH_THRESHOLD
        
    except Exception as e:
        logger.error(f"Error in VAD processing: {e}")
        return False

def transcriber():
    """
    Main transcription processing function.
    
    This function runs in the main thread and continuously processes audio
    data from the audio_queue. It accumulates audio blocks into chunks of
    CHUNK_DURATION seconds, applies voice activity detection, and transcribes
    speech-containing chunks using the Whisper model.
    
    Processing Pipeline:
        1. Retrieve audio blocks from the queue (with timeout)
        2. Accumulate blocks until CHUNK_DURATION is reached
        3. Concatenate and normalize audio data
        4. Apply VAD to filter out non-speech audio
        5. Transcribe speech chunks using Whisper model
        6. Print transcription results to console
    
    Thread Safety:
        This function runs in the main thread and communicates with the
        recorder thread through the audio_queue and audio_buffer.
        
    Error Handling:
        - queue.Empty exceptions are ignored (normal when no audio available)
        - Other exceptions are logged but don't stop the transcription process
        - KeyboardInterrupt triggers graceful shutdown
        
    Output:
        Transcription results are printed directly to stdout in real-time.
        Non-speech audio chunks are skipped to reduce processing overhead.
    """
    global audio_buffer, transcription_active
    
    logger.info("Transcription started. Speak into your microphone...")
    
    try:
        while transcription_active:
            try:
                # Get audio block from queue with timeout
                block = audio_queue.get(timeout=1.0)
                audio_buffer.append(block)
                
                # Check if we have enough audio for transcription
                total_frames = sum(len(b) for b in audio_buffer)
                if total_frames >= FRAMES_PER_CHUNK:
                    # Concatenate and trim to exact chunk size
                    audio_data = np.concatenate(audio_buffer)[:FRAMES_PER_CHUNK]
                    audio_buffer = []  # Reset buffer
                    
                    # Prepare audio for transcription
                    audio_data = audio_data.flatten().astype(np.float32)
                    
                    # Check if the audio contains speech before transcribing
                    if is_speech(audio_data):
                        # Transcribe the audio chunk
                        segments, _ = model.transcribe(
                            audio_data,
                            language="en",
                            beam_size=1
                        )
                        
                        # Print transcription results
                        for segment in segments:
                            if segment.text.strip():
                                print(f"{segment.text.strip()}")
                    else:
                        logger.debug("No speech detected, skipping transcription")
                            
            except queue.Empty:
                # Continue if no audio data available
                continue
            except Exception as e:
                logger.error(f"Error in transcription: {e}")
                
    except KeyboardInterrupt:
        logger.info("Transcription stopped by user.")
    finally:
        transcription_active = False
                
def signal_handler(sig, frame):
    """
    Signal handler for graceful shutdown on Ctrl+C (SIGINT).
    
    This function is called when the user presses Ctrl+C to stop the
    transcription. It performs a graceful shutdown by:
        1. Setting transcription_active to False to stop audio recording
        2. Waiting briefly for threads to clean up
        3. Stopping all audio streams
        4. Logging the shutdown process
        5. Exiting the application
    
    Args:
        sig (int): Signal number (SIGINT)
        frame (frame): Current stack frame
        
    Note:
        The function uses a try-except block for sd.stop() to handle cases
        where the audio stream might already be stopped or invalid.
    """
    global transcription_active
    logger.info("\nShutting down gracefully...")
    transcription_active = False
    
    # Give threads time to cleanup
    import time
    time.sleep(0.5)
    
    # Force stop all audio streams
    try:
        sd.stop()
    except:
        pass
    
    logger.info("Shutdown complete.")
    sys.exit(0)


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
    print(f"Audio: {SAMPLERATE}Hz | Chunk: {CHUNK_DURATION}s | VAD: {VAD_AGGRESSIVENESS}")
    print("\nInstructions:")
    print("- Speak clearly into your microphone")
    print("- Transcription will appear in real-time")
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