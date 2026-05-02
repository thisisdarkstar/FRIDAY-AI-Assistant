import logging
import os
import sys
import subprocess
import threading
import random
import re
import signal
import argparse
import time
import readline
from backend.utils.friday_logging import configure_logging, request_context

# Suppress pygame startup message and Win32 warnings FIRST
import warnings
warnings.filterwarnings("ignore")
os.environ['SDL_AUDIODRIVER'] = 'direct'

# Suppress Windows COM warnings - filter matches anywhere in message
warnings.filterwarnings("ignore", category=DeprecationWarning, message=".*Win32.*")
warnings.filterwarnings("ignore", category=DeprecationWarning, message=".*IUnknown.*")
warnings.filterwarnings("ignore", category=UserWarning, message=".*Win32.*")
warnings.filterwarnings("ignore", category=UserWarning, message=".*IUnknown.*")

# Global variables for signal handling
_shutdown_requested = False
_stt_instance = None
_voice_runtime = None


# ---------------------------------------------------------------------------
# LOGGING SETUP — must happen BEFORE any other imports
# ---------------------------------------------------------------------------
_project_root = os.path.dirname(os.path.abspath(__file__))
_log_file = configure_logging(log_file="friday.log", force=True)
# Suppress noisy library logs
for _lib in ("litellm", "openai", "httpx", "httpcore", "urllib3",
             "faster_whisper", "sounddevice", "comtypes", "pycaw"):
    logger = logging.getLogger(_lib)
    if logger:
        logger.setLevel(logging.WARNING)

# Suppress Windows COM warnings in web mode
import warnings
warnings.filterwarnings("ignore", message=".*IUnknown.*")
warnings.filterwarnings("ignore", message=".*Win32.*")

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
        "Boss! Your personal AI is online.",
        "Hey Boss. Friday at your service.",
        "Ready for action, Boss. What's the plan?",
        "Boss, all systems nominal. Waiting for your command.",
    ],
    "Guest": [
        "Identity unconfirmed. Running in guest mode.",
        "Couldn't verify your face. I'll help as best I can.",
        "Hello there! I don't recognize you, but I'm happy to help.",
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
    except Exception:
        logger.exception("[Auth] Subprocess error")
        return None


def _is_stop_command(text: str) -> bool:
    try:
        from backend.utils.voice_normalization import is_tts_interrupt
        return is_tts_interrupt(text, source="voice")
    except Exception:
        cleaned = re.sub(r"[^\w\s]", "", text.lower()).strip()
        return cleaned in {"stop", "quiet", "quit", "be quiet", "shut up", "thats enough", "enough"}


# ---------------------------------------------------------------------------
# Text Mode
# ---------------------------------------------------------------------------

def run_web_dashboard():
    """Run the FRIDAY web dashboard"""
    import os
    os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = '1'
    
    print("\n" + "="*50)
    print("FRIDAY AI - WEB DASHBOARD")
    print("="*50)
    print("\nStarting dashboard server...")
    print("Opening http://localhost:5173 in your browser...")
    print("Press Ctrl+C to stop\n")
    
    import os
    import subprocess
    import threading
    import time
    from backend.utils.audio_ducking import ensure_windows_audio_ducking_disabled

    ducking_status = ensure_windows_audio_ducking_disabled()
    if ducking_status.get("changed"):
        print("Disabled Windows communications audio ducking for this user.")
    elif not ducking_status.get("success"):
        print(f"Could not update Windows audio ducking setting: {ducking_status.get('error')}")
    
    # Try to open Chrome in app mode (like desktop_gui does)
    chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    edge_path = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    browser_flags = [
        "--app=http://localhost:5173",
        "--new-window",
        "--disable-features=WebRtcAllowInputVolumeAdjustment",
    ]
    
    if os.path.exists(chrome_path):
        browser_cmd = [chrome_path, *browser_flags]
    elif os.path.exists(edge_path):
        browser_cmd = [edge_path, *browser_flags]
    else:
        import webbrowser
        webbrowser.open_new('http://localhost:5173')
        browser_cmd = None
    
    # Start Flask server
    def start_server():
        from frontend import create_app
        app = create_app()
        import logging
        log = logging.getLogger('werkzeug')
        log.setLevel(logging.WARNING)
        app.run(host='0.0.0.0', port=5173, debug=False, threaded=True)
    
    flask_thread = threading.Thread(target=start_server, daemon=True)
    flask_thread.start()
    time.sleep(2)
    
    # Open browser
    if browser_cmd:
        subprocess.Popen(browser_cmd)
    else:
        import webbrowser
        webbrowser.open_new('http://localhost:5173')
    
    print("FRIDAY is now open! Press Ctrl+C to stop.\n")
    
    # Keep running
    while True:
        time.sleep(1)


# ---------------------------------------------------------------------------
# Desktop GUI Mode
# ---------------------------------------------------------------------------

def run_gui_mode():
    """Run the FRIDAY desktop GUI - opens native window"""
    print("\n" + "="*50)
    print("FRIDAY AI - DESKTOP GUI")
    print("="*50)
    print("\nLaunching desktop application...")
    print("Window should open automatically\n")
    
    from friday_gui.desktop_gui import main
    main()  # This blocks until window closes
    
    print("\nGUI closed")


# ---------------------------------------------------------------------------
# Text Mode
# ---------------------------------------------------------------------------

def run_text_mode():
    """Run Friday in text-based mode (no voice)."""
    print("\n" + "="*50)
    print("FRIDAY AI - TEXT MODE")
    print("="*50)
    print("Type 'exit' or 'quit' to stop\n")
    
    try:
        from backend.core.tts import speak
        from backend.agent import FridayAgent
        
        agent = FridayAgent()
        print(f"Friday Agent initialized")
        print(f"Model: {agent.config.get('model_name', 'qwen2.5-1.5b-instruct')}")
        try:
            from backend.tools.reminders import restore_on_startup
            restore_on_startup()
        except Exception:
            logger.warning("Could not restore reminders on startup", exc_info=True)
        print("\n" + "-"*50 + "\n")
        
    except Exception as e:
        logger.exception("Failed to initialize text-mode agent")
        print(f"Failed to initialize agent: {e}")
        return
    
    print("Friday: Hello Boss! I'm ready. Type your command below.\n")
    
    # Setup readline history
    histfile = os.path.join(os.path.expanduser("~"), ".friday_history")
    try:
        readline.read_history_file(histfile)
    except FileNotFoundError:
        pass
    
    while True:
        try:
            user_input = input("You: ").strip()
            
            if not user_input:
                continue
            
            # Add to history
            readline.add_history(user_input)
            readline.write_history_file(histfile)
            
            if user_input.lower() in ['exit', 'quit', 'q', 'bye']:
                print("\nFriday: Goodbye, Boss!")
                break
            
            # Process the input
            with request_context(prefix="text"):
                result = agent.process(user_input, return_intent=False)
            print(f"Friday: {result}\n")
            
        except KeyboardInterrupt:
            print("\n\nFriday: Goodbye, Boss!")
            break
        except Exception as e:
            logger.exception("Text-mode command failed")
            print(f"Error: {e}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    # Parse arguments
    parser = argparse.ArgumentParser(description="Friday AI Assistant")
    parser.add_argument('-t', '--text', action='store_true', help='Run in text mode (no voice)')
    parser.add_argument('-v', '--voice', action='store_true', help='Run in voice mode (default)')
    parser.add_argument('-u', '--gui', action='store_true', help='Launch desktop GUI with voice')
    parser.add_argument('-w', '--web', action='store_true', help='Run web dashboard only')
    args = parser.parse_args()
    
    # Run web dashboard if requested
    if args.web or '-w' in sys.argv:
        run_web_dashboard()
        return
    
    # Run desktop GUI if requested
    if args.gui or '-u' in sys.argv:
        run_web_dashboard()
        return
    
    # Run text mode if requested
    if args.text or '-t' in sys.argv:
        run_text_mode()
        return
    
    global _shutdown_requested, _stt_instance, _voice_runtime
    
    def _signal_handler(signum, frame):
        global _shutdown_requested, _stt_instance, _voice_runtime
        _shutdown_requested = True
        print("\n[*] Shutting down...", flush=True)
        # Flush logging
        try:
            for h in logging.root.handlers:
                h.flush()
        except:
            pass
        # Try to stop STT if running
        try:
            if _stt_instance:
                _stt_instance.stop()
        except:
            pass
        try:
            if _voice_runtime:
                _voice_runtime.stop()
        except:
            pass
        # Force exit
        import os
        os._exit(0)
    
    # Register signal handlers
    signal.signal(signal.SIGINT, _signal_handler)
    signal.signal(signal.SIGTERM, _signal_handler)
    
    print("Friday AI - Say 'Friday' to activate\n")

    try:
        from backend.core.voice_runtime import VoiceRuntime
        from backend.utils.voice_trigger.listen import wait_for_trigger
        _voice_runtime = VoiceRuntime()
        _stt_instance = _voice_runtime.command_stt
        triggered = wait_for_trigger(runtime=_voice_runtime)
    except BaseException as e:
        logger.critical("Voice trigger failed: %s", e)
        sys.exit(1)

    if _shutdown_requested or triggered is False:
        sys.exit(0)

    if not triggered or _voice_runtime is None:
        sys.exit(0)

    stt = _voice_runtime.command_stt

    print("\nActivated!\n")

    import time as _time
    _time.sleep(0.3)

    try:
        from backend.core.tts import speak
        from backend.agent import FridayAgent

        agent = FridayAgent()
        logger.info("Friday Agent initialized")
        logger.info("Using model: %s", agent.config.get("model_name", "qwen2.5-1.5b-instruct"))

        try:
            from backend.tools.reminders import restore_on_startup
            restore_on_startup()
        except Exception:
            logger.warning("Could not restore reminders on startup", exc_info=True)

    except BaseException as e:
        logger.critical("Initialisation failed: %s", e, exc_info=True)
        sys.exit(1)


    greeting = _greeting_for("Boss")
    print(f"{greeting}\n")
    speak(greeting, gender="female", block=True)


    # ------------------------------------------------------------------
    # STEP 4 — Conversation loop
    # ------------------------------------------------------------------
    from backend.core.tts import stop as stop_tts

    # Only one chatbot request at a time.
    _bot_lock = threading.Lock()
    sleep_requested = threading.Event()
    
    # Use a class to avoid global scope issues with threads
    class State:
        is_speaking = False
    
    _state = State()
    logger.info("Conversation loop started")

    def process_response(text: str):
        logger.info("process_response called with: %r", text[:200])
        
        # Skip if we're still speaking (mic feedback loop prevention)
        if _state.is_speaking:
            logger.info("Skipping input while speaking: %r", text[:200])
            return
        
        if not _bot_lock.acquire(blocking=False):
            return
        try:
            with request_context(prefix="voice"):
                # Use streaming mode for low-latency voice UX
                result = agent.process(text, return_intent=True, stream=True)
                generator, intent_cat = result

                logger.info("Voice command routed to intent=%s", intent_cat)
                _state.is_speaking = True
                last_request_id = None

                # Consume chunks as they arrive (sentence-by-sentence)
                for chunk in generator:
                    if not chunk:
                        continue

                    # Check for FRIDAY sleep command (sent as a special chunk)
                    if chunk == "FRIDAY_SLEEP":
                        print("Friday: Going to sleep. Say 'Friday' to wake me up.")
                        try:
                            speak("Going to sleep. Say Friday to wake me up.", block=True)
                        finally:
                            _state.is_speaking = False
                        sleep_requested.set()
                        stt.stop()
                        return

                    if chunk.lower().startswith("i encountered an error"):
                        print(f"Friday Error: {chunk}")
                        speak("I'm sorry, I encountered an error processing that.", block=True)
                        break
                    
                    # Print and speak the chunk immediately
                    print(f"Friday: {chunk}")
                    last_request_id = speak(chunk, block=False)
                
                # Wait for the final chunk to finish playing before clearing is_speaking
                if last_request_id:
                    # We need a way to wait for a specific request ID
                    # For now, we'll just wait for the mixer to go idle
                    import time
                    from backend.core.tts import is_playing
                    while is_playing():
                        time.sleep(0.1)

        except Exception as e:
            logger.exception("process_response failed: %s", e)
        finally:
            _state.is_speaking = False
            _bot_lock.release()

    def on_user_speech(text: str, confidence: float = 1.0):
        if not text:
            return

        if _is_stop_command(text):
            print(f"You: {text}")
            stop_tts()
            return

        if _state.is_speaking:
            logger.info("Ignoring input while speaking: %s", text)
            return

        print(f"You: {text}")
        threading.Thread(target=process_response, args=(text,), daemon=True).start()


    def on_vad_speech_detected():
        """
        Fired at VAD utterance *onset* — before Whisper transcription is ready.

        If TTS is currently playing we stop it immediately so the user can
        speak without waiting for the agent to finish talking.  The full
        transcription will still arrive via on_user_speech() a moment later.
        """
        if _state.is_speaking:
            logger.info("[BargIn] VAD onset while speaking — stopping TTS immediately")
            stop_tts()
            _state.is_speaking = False





    farewell = "Goodbye, Boss."

    while not _shutdown_requested:
        print(f"Listening...\n")
        try:
            _voice_runtime.start_command_loop(
                callback=on_user_speech,
                on_speech_onset=on_vad_speech_detected,
            )
        except KeyboardInterrupt:
            print(f"\n{farewell}")
            stt.stop()
            break
        except Exception:
            logger.exception("Runtime error")
            stt.stop()
            break

        if _shutdown_requested:
            break

        if not sleep_requested.is_set():
            break

        sleep_requested.clear()
        print("\nFriday AI - Say 'Friday' to activate\n")
        try:
            from backend.utils.voice_trigger.listen import wait_for_trigger
            triggered = wait_for_trigger(runtime=_voice_runtime)
            _stt_instance = _voice_runtime.command_stt
        except Exception:
            logger.exception("Failed to re-enter trigger mode")
            break

        if not triggered or _voice_runtime is None:
            break

        stt = _voice_runtime.command_stt

        print("\nActivated!\n")
        _state.is_speaking = True
        try:
            speak("I'm back, Boss.", gender="female", block=True)
        finally:
            _state.is_speaking = False


if __name__ == "__main__":
    main()
