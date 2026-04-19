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

from backend.core.voice_runtime import VoiceRuntime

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
CONFIDENCE_THRESHOLD = float(os.getenv("TRIGGER_CONFIDENCE_THRESHOLD", "0.35"))


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def wait_for_trigger(trigger_word: str = TRIGGER_WORD, runtime: VoiceRuntime | None = None):
    """
    Block until *trigger_word* is heard, returning only trigger state.

    Returns
    -------
    True – trigger heard.
    False – Ctrl+C or initialisation error.
    """
    voice_runtime = runtime or VoiceRuntime()

    logger.info(f"[VoiceTrigger] Listening for trigger word: '{trigger_word}'")
    print(f"[*] Waiting for trigger word: '{trigger_word}' ... (speak now, or Ctrl+C to quit)")
    logger.info("[VoiceTrigger] Press Ctrl+C to exit.")

    try:
        return voice_runtime.wait_for_trigger(
            trigger_word=trigger_word,
            confidence_threshold=CONFIDENCE_THRESHOLD,
        )
    except KeyboardInterrupt:
        logger.info("\n[VoiceTrigger] Interrupted by user.")
        voice_runtime.stop()
        return False
    except Exception as e:
        logger.info(f"[VoiceTrigger] Stopped: {e}")
        voice_runtime.stop()
        return False

