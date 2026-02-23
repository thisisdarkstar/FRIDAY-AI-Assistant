import logging
import os
import sys
import threading
import random
import re
import string


# ---------------------------------------------------------------------------
# LOGGING SETUP — must happen BEFORE any other imports
# ---------------------------------------------------------------------------
_project_root = os.path.dirname(os.path.abspath(__file__))
_log_dir  = os.path.join(_project_root, "backend", "logs")
_log_file = os.path.join(_log_dir, "friday.log")
os.makedirs(_log_dir, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    filename=_log_file,
    filemode="a",
    encoding="utf-8",
    force=True,
)
for _lib in ("litellm", "openai", "httpx", "httpcore", "urllib3",
             "faster_whisper", "sounddevice"):
    logging.getLogger(_lib).setLevel(logging.WARNING)

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
AUTHORISED_USERS = {"Boss"}

_GREETINGS = {
    "Boss": [
        "Welcome, Boss. All systems online.",
        "Good to see you, Boss. Ready when you are.",
        "Hello Boss, Friday reporting for duty.",
    ],
    "Guest": [
        "Identity unconfirmed. Running in guest mode.",
        "Couldn't verify your face. I'll help as best I can.",
    ],
}

def _greeting_for(name: str) -> str:
    return random.choice(_GREETINGS.get(name, [f"Hello {name}."]))


# ---------------------------------------------------------------------------
# Face auth via isolated subprocess  (crash-safe)
# ---------------------------------------------------------------------------
_AUTH_RUNNER = os.path.join(
    _project_root,
    "backend", "utils", "face_recognition", "face_auth_runner.py"
)

def _face_auth_subprocess(timeout: int = 15) -> str | None:
    """
    Run face auth in a fully isolated subprocess so any dlib/CUDA/TF crash
    cannot kill the Friday process.

    Returns the identified name (e.g. "Boss") or None.
    """
    try:
        result = subprocess.run(
            [sys.executable, _AUTH_RUNNER],
            timeout=timeout,
            capture_output=True,
            text=True,
        )
        name = result.stdout.strip()
        if result.returncode != 0:
            logger.warning("[Auth] subprocess exit code %d: %s",
                           result.returncode, result.stderr.strip()[:200])
        return name if name else None
    except subprocess.TimeoutExpired:
        logger.warning("[Auth] Face auth subprocess timed out.")
        print("⏱  Face auth timed out.", flush=True)
        return None
    except Exception as e:
        logger.error("[Auth] Subprocess error: %s", e)
        return None


# ---------------------------------------------------------------------------
# Stop-word check
# ---------------------------------------------------------------------------
_STOP_WORDS    = ["shut up", "stop", "quiet", "silence", "pause", "shh", "enough"]
_STOP_PATTERN  = re.compile(
    r'\b(' + '|'.join(re.escape(w) for w in _STOP_WORDS) + r')\b'
)

def _is_stop_command(text: str) -> bool:
    cleaned = text.lower().translate(str.maketrans("", "", string.punctuation)).strip()
    return bool(_STOP_PATTERN.search(cleaned))


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    # ------------------------------------------------------------------
    # STEP 1 — Wait for the voice trigger word
    # ------------------------------------------------------------------
    print("\nFriday AI - standing by for trigger word...")
    print("(Say 'Friday' to wake me up, or press Ctrl+C to quit)\n")

    try:
        from backend.utils.voice_trigger.listen import wait_for_trigger
        stt, triggered = wait_for_trigger()
    except BaseException as e:
        logger.critical("Voice trigger failed: %s", e)
        print(f"❌  Voice trigger error ({type(e).__name__}: {e})")
        sys.exit(1)

    if not triggered or stt is None:
        print("No trigger detected. Goodbye.")
        sys.exit(0)


    print("\n✅  Trigger received — booting up...")

    # ------------------------------------------------------------------
    # STEP 2 — Boot the assistant
    # ------------------------------------------------------------------
    import time as _time
    _time.sleep(0.3)

    try:
        from backend.TextToSpeech import speak
        from backend.Chatbot import FridayBot

        bot = FridayBot()
        logger.info("Chatbot initialised: %s", bot.config["model_name"])
        # stt is already loaded from trigger detection — no second model init needed
        logger.info("Reusing trigger STT model for conversation.")

    except BaseException as e:
        logger.critical("Initialisation failed: %s", e, exc_info=True)
        print(f"\n❌  Initialisation failed ({type(e).__name__}: {e})")
        print("    Check backend/logs/friday.log for details.")
        sys.exit(1)


    greeting = _greeting_for("Boss")
    print(f"\n🚀  {greeting}\n")
    speak(greeting, gender="female")


    # ------------------------------------------------------------------
    # STEP 4 — Conversation loop
    # ------------------------------------------------------------------
    from backend.TextToSpeech import stop as stop_tts

    # Only one chatbot request at a time.
    # Without this: concurrent STT fragments each spawn a thread, their
    # print() calls interleave into garbled output and _commit_interaction()
    # race-corrupts context_messages so the model loses conversation history.
    _bot_lock = threading.Lock()

    def process_response(text: str):
        if not _bot_lock.acquire(blocking=False):
            # Another response is already being generated — discard this fragment.
            logger.debug("process_response: bot busy, discarding: %s", text[:40])
            return
        try:
            response = bot.chat(text, stream=False)
            if not response:
                return
            if response.lower().startswith("i encountered an error"):
                print("Friday: (connection issue — is LM Studio running?)")
                logger.error("Chatbot error string: %s", response)
            else:
                print(f"Friday: {response}")
                speak(response, gender="female")
        except Exception as e:
            logger.error("process_response: %s", e)
        finally:
            _bot_lock.release()

    def on_user_speech(text: str):
        if not text:
            return
        print(f"You: {text}")

        if _is_stop_command(text):
            stop_tts()
            return

        threading.Thread(target=process_response, args=(text,), daemon=True).start()




    farewell = "Goodbye, Boss."

    print(f"🎙   Listening... (Press Ctrl+C to exit)\n")

    try:
        stt.start_listening(callback=on_user_speech)
    except KeyboardInterrupt:
        print(f"\n👋  {farewell}")
        stt.stop()
    except Exception as e:
        logger.error("Runtime error: %s", e)
        stt.stop()


if __name__ == "__main__":
    main()
