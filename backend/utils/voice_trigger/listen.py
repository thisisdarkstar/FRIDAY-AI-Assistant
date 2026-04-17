"""
Voice Trigger Module
--------------------
Provides `wait_for_trigger()` which blocks until the configured trigger word
is heard via the microphone.  This module is intended to be *imported* by
main.py - it should NOT be run directly to launch main.py.
"""

import sys
import os
import logging

# ---------------------------------------------------------------------------
# Path bootstrap (keeps imports working regardless of CWD)
# ---------------------------------------------------------------------------
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_dir, "../../../"))
if project_root not in sys.path:
    sys.path.append(project_root)

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
log_dir = os.path.join(project_root, "backend", "logs")
os.makedirs(log_dir, exist_ok=True)
log_file = os.path.join(log_dir, "voice_trigger.log")

logger = logging.getLogger("VoiceTrigger")
logger.setLevel(logging.INFO)

if not logger.hasHandlers():
    # File handler only — no console handler.
    # The console is owned by main.py's print() calls.
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setFormatter(
        logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
    )
    logger.addHandler(file_handler)

logger.propagate = False

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
TRIGGER_WORD = "friday"
MODEL_SIZE = os.getenv("TRIGGER_MODEL_SIZE", "base")
DEVICE = os.getenv("TRIGGER_DEVICE", "cpu")
COMPUTE_TYPE = os.getenv("TRIGGER_COMPUTE_TYPE", "int8")
CONFIDENCE_THRESHOLD = float(os.getenv("TRIGGER_CONFIDENCE_THRESHOLD", "0.35"))


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def wait_for_trigger(trigger_word: str = TRIGGER_WORD,
                     model_size: str   = MODEL_SIZE,
                     device: str       = DEVICE,
                     compute_type: str = COMPUTE_TYPE):
    """
    Block until *trigger_word* is heard, then return the live SpeechToText
    object so the caller can reuse it for conversation — no second model load.

    Returns
    -------
    (stt,  True) – trigger heard; stt is stopped but still in memory.
    (None, False) – Ctrl+C or initialisation error.
    """
    try:
        from backend.core.stt import SpeechToText
    except ImportError as e:
        logger.error(f"Failed to import SpeechToText: {e}")
        return None, False

    logger.info(f"[VoiceTrigger] Initializing model '{model_size}' on '{device}' with {compute_type}…")

    try:
        stt = SpeechToText(model_size=model_size, device=device, compute_type=compute_type, mode="wake")
    except Exception as e:
        logger.error(f"[VoiceTrigger] Could not initialise SpeechToText: {e}")
        return None, False

    triggered = False

    def _on_speech(text: str, confidence: float = 1.0):
        nonlocal triggered
        if not text:
            return
        logger.info(f"[VoiceTrigger] Heard: '{text}' (confidence: {confidence:.2f})")
        
        # Check confidence threshold
        if confidence < CONFIDENCE_THRESHOLD:
            logger.info(f"[VoiceTrigger] Confidence {confidence:.2f} below threshold {CONFIDENCE_THRESHOLD}")
            return
        
        # Check if trigger word is in the transcribed text
        if trigger_word.lower() in text.lower():
            logger.info(f"[VoiceTrigger] ✅ Trigger word '{trigger_word}' detected!")
            triggered = True
            stt.stop()   # unblocks start_listening()

    logger.info(f"[VoiceTrigger] Listening for trigger word: '{trigger_word}'")
    print(f"[*] Waiting for trigger word: '{trigger_word}' ... (speak now, or Ctrl+C to quit)")
    logger.info("[VoiceTrigger] Press Ctrl+C to exit.")

    try:
        stt.start_listening(callback=_on_speech, mode="wake")   # blocks here
    except KeyboardInterrupt:
        logger.info("\n[VoiceTrigger] Interrupted by user.")
        stt.stop()
        return None, False
    except Exception as e:
        logger.info(f"[VoiceTrigger] Stopped: {e}")
        stt.stop()
        return None, False
    finally:
        stt.stop()   # idempotent — safe even if already stopped

    if triggered:
        return stt, True   # hand live model to main.py for reuse
    return None, False

