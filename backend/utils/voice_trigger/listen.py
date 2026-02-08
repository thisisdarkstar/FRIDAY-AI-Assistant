import sys
import os
import subprocess
import logging
import time

# Add the project root to sys.path to allow imports from backend
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_dir, "../../../"))
if project_root not in sys.path:
    sys.path.append(project_root)

# Setup Logging
log_dir = os.path.join(project_root, "backend", "logs")
os.makedirs(log_dir, exist_ok=True)
log_file = os.path.join(log_dir, "voice_trigger.log")

# Configure a specific logger for this script
logger = logging.getLogger("VoiceTrigger")
logger.setLevel(logging.INFO)

# Clear existing handlers to prevent duplicates if re-imported
if logger.hasHandlers():
    logger.handlers.clear()

# File Handler
file_handler = logging.FileHandler(log_file, encoding='utf-8')
file_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
logger.addHandler(file_handler)

# Console Handler
# On Windows, standard streams might not support UTF-8 characters (emojis).
# We use a StreamHandler that defaults to sys.stderr.
console_handler = logging.StreamHandler()
console_handler.setFormatter(logging.Formatter('%(message)s'))
logger.addHandler(console_handler)

# Prevent propagation to the root logger (which might be configured by imported modules)
logger.propagate = False

try:
    from backend.SpeechToText import SpeechToText
except ImportError as e:
    logger.error(f"Error importing SpeechToText: {e}")
    logger.error(f"Please run this script from the project root or ensure dependencies are installed.")
    sys.exit(1)

# Configuration
TRIGGER_WORD = "friday"
MODEL_SIZE = "tiny" # Use tiny for faster inference/lower latency
DEVICE = "cuda" # Default to cuda, falls back if not available

def start_main():
    """Starts the main application."""
    logger.info(f"\n[!] Trigger '{TRIGGER_WORD}' detected! Launching main system...")
    
    main_script_path = os.path.join(project_root, "main.py")
    python_executable = sys.executable
    
    try:
        # Run main.py using subprocess
        subprocess.run([python_executable, main_script_path], check=True)
    except subprocess.CalledProcessError as e:
        logger.error(f"Error running main.py: {e}")
    except KeyboardInterrupt:
        logger.info("\nMain process interrupted.")

def listen_and_trigger():
    logger.info(f"Initializing Trigger Detection (Model: {MODEL_SIZE})...")
    logger.info(f"Using Python: {sys.executable}")
    
    # Initialize SpeechToText
    try:
        stt = SpeechToText(model_size=MODEL_SIZE, device=DEVICE)
    except Exception as e:
        logger.error(f"Failed to initialize SpeechToText: {e}")
        return

    triggered = False

    def on_speech_detected(text):
        nonlocal triggered
        if text:
            # Clean logging of what was heard
            logger.info(f"Heard: {text}")
            
            # Simple keyword check
            if TRIGGER_WORD in text.lower():
                logger.info(f"[+] Trigger detected!")
                triggered = True
                stt.stop() # Signals the storage loop to exit

    logger.info(f"\n[*] Listening for trigger word: '{TRIGGER_WORD}'...")
    logger.info("Press Ctrl+C to exit.")

    try:
        # start_listening blocks until stop() is called or KeyboardInterrupt
        stt.start_listening(callback=on_speech_detected)
        
        if triggered:
            # Launch main app
            start_main()
            
    except KeyboardInterrupt:
        logger.info("\n[-] Exiting trigger listener.")
    finally:
        stt.stop()

if __name__ == "__main__":
    listen_and_trigger()
