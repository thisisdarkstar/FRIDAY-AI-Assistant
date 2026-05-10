import atexit
import logging
import os
import sys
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
# LOGGING SETUP - must happen BEFORE any other imports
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

# Prevent Windows from sleeping while FRIDAY is running
from backend.utils.wake_lock import acquire as _wake_acquire, release as _wake_release
_wake_acquire()
atexit.register(_wake_release)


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
    from frontend import dashboard_bind_host, dashboard_bind_port, dashboard_url

    host = dashboard_bind_host()
    port = dashboard_bind_port()
    url = dashboard_url(host, port)

    print("\n" + "="*50)
    print("FRIDAY AI - WEB DASHBOARD")
    print("="*50)
    print("\nStarting dashboard server...")
    print(f"Opening {url} in your browser...")
    print("Press Ctrl+C to stop\n")
    
    import threading
    import time
    from backend.utils.app_window import open_app_window, prepare_app_window_environment

    ducking_status = prepare_app_window_environment()
    if ducking_status.get("changed"):
        print("Disabled Windows communications audio ducking for this user.")
    elif not ducking_status.get("success"):
        print(f"Could not update Windows audio ducking setting: {ducking_status.get('error')}")

    # Start Flask server
    def start_server():
        from frontend import create_app
        app = create_app()
        import logging
        log = logging.getLogger('werkzeug')
        log.setLevel(logging.WARNING)
        app.run(host=host, port=port, debug=False, threaded=True)
    
    flask_thread = threading.Thread(target=start_server, daemon=True)
    flask_thread.start()
    time.sleep(2)
    
    open_app_window(url, new_window=True)
    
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
                result = agent.process(user_input, return_intent=False, stream=True)
            for chunk in result:
                print(f"Friday: {chunk}", end="", flush=True)
            print()
            print()
            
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
        _wake_release()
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
    # STEP 4 - Conversation loop
    # ------------------------------------------------------------------
    from backend.core.tts import stop as stop_tts

    # Only one chatbot request at a time.
    _bot_lock = threading.Lock()
    sleep_requested = threading.Event()
    
    # Use a class to avoid global scope issues with threads
    class State:
        is_speaking = False
    
    _state = State()
    # 1-slot pending command: holds the most recent command that arrived while
    # the bot lock was held.  Cleared and re-dispatched after each response.
    _pending: list[tuple[str, float]] = []   # max len 1: (text, t_received)
    logger.info("Conversation loop started")

    def process_response(text: str, t_received: float = 0.0):
        logger.info("process_response called with: %r", text[:200])

        # Skip if we're still speaking (mic feedback loop prevention)
        if _state.is_speaking:
            logger.info("Skipping input while speaking: %r", text[:200])
            return

        if not _bot_lock.acquire(blocking=False):
            # Queue this as the pending command (most-recent-wins).
            _pending.clear()
            _pending.append((text, t_received or time.perf_counter()))
            logger.info("Queued pending command: %r", text[:80])
            return
        try:
            with request_context(prefix="voice"):
                t0 = t_received or time.perf_counter()
                # Use streaming mode for low-latency voice UX
                result = agent.process(text, return_intent=True, stream=True)
                generator, intent_cat = result

                t_routed = time.perf_counter()
                logger.info(
                    "Voice routing %.0fms  intent=%s",
                    (t_routed - t0) * 1000, intent_cat,
                )
                _state.is_speaking = True
                last_request_id = None
                first_chunk = True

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

                    if first_chunk:
                        logger.info(
                            "First TTS chunk %.0fms from speech end",
                            (time.perf_counter() - t0) * 1000,
                        )
                        first_chunk = False

                    # Print and speak the chunk immediately
                    print(f"Friday: {chunk}")
                    last_request_id = speak(chunk, block=False)

                # Wait for the final chunk to finish playing before clearing is_speaking
                if last_request_id:
                    from backend.core.tts import is_playing
                    while is_playing():
                        time.sleep(0.05)

        except Exception as e:
            logger.exception("process_response failed: %s", e)
        finally:
            _state.is_speaking = False
            _bot_lock.release()
            # Run the pending command if one arrived while we were busy.
            if _pending:
                pending_text, pending_t = _pending.pop()
                logger.info("Dispatching queued command: %r", pending_text[:80])
                threading.Thread(
                    target=process_response,
                    args=(pending_text, pending_t),
                    daemon=True,
                ).start()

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

        t_received = time.perf_counter()
        print(f"You: {text}")
        threading.Thread(
            target=process_response,
            args=(text, t_received),
            daemon=True,
        ).start()


    def on_vad_speech_detected():
        """
        Fired at VAD utterance *onset* - before Whisper transcription is ready.

        If TTS is currently playing we stop it immediately so the user can
        speak without waiting for the agent to finish talking.  The full
        transcription will still arrive via on_user_speech() a moment later.
        """
        if _state.is_speaking:
            logger.info("[BargIn] VAD onset while speaking - stopping TTS immediately")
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
