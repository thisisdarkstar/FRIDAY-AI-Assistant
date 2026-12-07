"""
FRIDAY AI - Main Entrypoint (Renewed Open-Source Architecture)
Supports:
  -w : Modern FastAPI Web Dashboard & WebSocket Server
  -t : Text CLI Mode with SQLite Semantic Memory
  -v : Real-time Voice Mode with Silero VAD v5, STT, and TTS with Barge-In
  -u : Desktop GUI Mode
"""

import os
import sys

# Under pythonw.exe (silent GUI launcher), sys.stdout/sys.stderr are None.
# Redirect them so print() and uvicorn's logging/isatty() checks never crash.
if sys.stdout is None or sys.stderr is None:
    _log_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs")
    os.makedirs(_log_dir, exist_ok=True)
    _silent_stream = open(os.path.join(_log_dir, "launcher.log"), "a", encoding="utf-8", buffering=1)
    if sys.stdout is None:
        sys.stdout = _silent_stream
    if sys.stderr is None:
        sys.stderr = _silent_stream

import warnings
warnings.filterwarnings("ignore")

from dotenv import load_dotenv
load_dotenv(override=True)

import backend.logging_config
import argparse
import asyncio
import logging
import os
import sys
import time
import uvicorn

from backend.agent.core import friday_agent
from backend.memory.store import memory_store
from backend.voice.engine import voice_engine
from backend.tools.apps import ensure_interactive_desktop

# Attach to interactive Windows desktop if running on Windows
ensure_interactive_desktop()

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("FRIDAY")


def ensure_ollama_running(base_url: str = "http://127.0.0.1:11434", timeout_s: float = 20.0) -> bool:
    """Ensure local Ollama server is running before starting FRIDAY; auto-start 'ollama serve' if down."""
    import shutil
    import subprocess
    import urllib.request

    provider = os.getenv("LLM_PROVIDER", "ollama").strip().lower()
    if provider and "ollama" not in provider:
        return True

    tags_url = f"{base_url.rstrip('/')}/api/tags"

    def _is_up() -> bool:
        try:
            with urllib.request.urlopen(tags_url, timeout=1.5) as resp:
                return resp.status == 200
        except Exception:
            return False

    if _is_up():
        logger.info("[Startup] Ollama engine verified online.")
        return True

    logger.warning("[Startup] Ollama is not running. Attempting to start 'ollama serve'...")
    ollama_bin = shutil.which("ollama") or os.path.expandvars(r"%LOCALAPPDATA%\Programs\Ollama\ollama.exe")
    if not ollama_bin or not os.path.exists(ollama_bin):
        logger.error("[Startup] Ollama executable not found. Please install or start Ollama manually.")
        return False

    try:
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0
        subprocess.Popen(
            [ollama_bin, "serve"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=flags,
        )
    except Exception as ex:
        logger.error(f"[Startup] Failed to launch Ollama: {ex}")
        return False

    deadline = time.time() + timeout_s
    while time.time() < deadline:
        if _is_up():
            logger.info("[Startup] Ollama engine started and ready.")
            return True
        time.sleep(0.4)

    logger.error(f"[Startup] Ollama did not respond at {tags_url} within {timeout_s:.0f}s.")
    return False


def run_web_dashboard(host: str = "127.0.0.1", port: int = 9999):
    """Run the modern FastAPI Web Dashboard & WebSocket Server."""
    print("\n" + "=" * 55)
    print("  FRIDAY AI - ASYNC CORE SERVER & DASHBOARD")
    print("=" * 55)
    print(f"\n[+] Starting FastAPI server on http://{host}:{port}")
    print(f"[+] WebSockets enabled on ws://{host}:{port}/ws")
    print("[+] Press Ctrl+C to stop.\n")
    
    # Launch dedicated standalone Chrome app window (isolated profile, no browser clutter)
    try:
        from backend.server.app_window import launch_app_window_delayed
        launch_app_window_delayed(f"http://{host}:{port}", delay_s=1.2)
    except Exception as _app_err:
        logger.debug(f"App window launch note: {_app_err}")

    uvicorn.run("backend.server.app:app", host=host, port=port, log_level="info")


def run_text_mode():
    """Run FRIDAY in interactive terminal text mode."""
    print("\n" + "=" * 55)
    print("  FRIDAY AI - INTERACTIVE TEXT MODE")
    print("=" * 55)
    print("Type your message or 'exit' / 'quit' to stop.\n")

    user_name = memory_store.get_preference("user_name", "Boss")
    print(f"Friday: Hello {user_name}! All systems online. How can I assist you?\n")

    while True:
        try:
            query = input(f"{user_name}: ").strip()
            if not query:
                continue
            if query.lower() in {"exit", "quit", "q", "bye"}:
                print("\nFriday: Goodbye, Boss!\n")
                break

            memory_store.log_interaction(role="user", content=query)
            
            # Execute async agent query
            result = asyncio.run(friday_agent.run_step(query))
            response = result.get("response", "")
            
            memory_store.log_interaction(role="assistant", content=response)
            
            print(f"\nFriday: {response}\n")
            if result.get("tools_called"):
                print(f"[Tools Executed: {', '.join(result['tools_called'])}]\n")

        except KeyboardInterrupt:
            print("\n\nFriday: Goodbye, Boss!\n")
            break
        except Exception as e:
            logger.error(f"Command error: {e}")
            print(f"\n[!] Error: {e}\n")


def list_microphones():
    """List all available audio input devices."""
    try:
        import sounddevice as sd
        devices = sd.query_devices()
        default_in, _ = sd.default.device
        print("\n" + "=" * 65)
        print("  AVAILABLE MICROPHONES / AUDIO INPUT DEVICES")
        print("=" * 65)
        for i, d in enumerate(devices):
            if d.get("max_input_channels", 0) > 0:
                is_def = " [Default]" if i == default_in else ""
                print(f"  [{i}] {d['name']}{is_def}")
        print("=" * 65)
        print("To launch FRIDAY with a specific mic, use:")
        print("  python main.py -v --mic <device_id_or_name>")
        print("Or set in your .env file:")
        print("  FRIDAY_AUDIO_INPUT_DEVICE=<device_id_or_name>\n")
    except Exception as e:
        print(f"Error querying audio devices: {e}")


def resolve_mic_device(mic_param=None):
    """Resolve microphone index or name substring to a valid sounddevice input index."""
    param = mic_param if mic_param is not None else os.getenv("FRIDAY_AUDIO_INPUT_DEVICE", "").strip()
    if not param:
        return None
    try:
        import sounddevice as sd
        devices = sd.query_devices()
        try:
            idx = int(param)
            if 0 <= idx < len(devices) and devices[idx].get("max_input_channels", 0) > 0:
                return idx
        except ValueError:
            pass
        param_lower = str(param).lower()
        for i, d in enumerate(devices):
            if d.get("max_input_channels", 0) > 0 and param_lower in d["name"].lower():
                return i
    except Exception as e:
        logger.warning(f"Could not resolve microphone device '{param}': {e}")
    return None


def run_voice_mode(mic_device=None):
    """Run FRIDAY with real-time audio capture, Silero VAD, STT, and TTS.

    Architecture (fixed): the realtime sounddevice callback does ONLY cheap, non-blocking
    work — it feeds the VAD and buffers speech. Completed utterances are pushed onto a queue
    and consumed by a dedicated worker thread that runs the agent and speaks. Running the
    agent/TTS inside the audio callback (the previous behaviour) blocked the realtime audio
    thread and dropped frames/crashed. The mic stream is also auto-restarted on device errors.
    """
    print("\n" + "=" * 55)
    print("  FRIDAY AI - REAL-TIME VOICE MODE")
    print("=" * 55)
    print("Silero VAD v5 + faster-whisper STT + Barge-In active.")
    print("Listening through microphone... (Press Ctrl+C to stop)\n")

    import queue
    import threading

    try:
        import sounddevice as sd
        import numpy as np
    except Exception as e:
        logger.error(f"Voice mode requires sounddevice + numpy: {e}")
        return

    sample_rate = 16000
    block_size = 512  # 32ms chunks for low-latency VAD

    mic_idx = resolve_mic_device(mic_device)
    if mic_idx is not None:
        try:
            dev_name = sd.query_devices(mic_idx)["name"]
            print(f"[+] Using Microphone [{mic_idx}]: {dev_name}")
        except Exception:
            pass
    else:
        try:
            def_in, _ = sd.default.device
            dev_name = sd.query_devices(def_in)["name"]
            print(f"[+] Using Default Microphone [{def_in}]: {dev_name}")
        except Exception:
            pass

    # Thread-safe handoff of finalized utterances / wake events from the audio callback to the worker.
    utterance_queue: "queue.Queue" = queue.Queue(maxsize=8)
    stop_event = threading.Event()

    CONVERSATIONAL_WINDOW_S = 12.0
    voice_state = {
        "wake_armed": False,
        "last_wake_time": 0.0,
        "is_recording_speech": False,
        "silence_counter": 0,
    }

    # --- Worker thread: agent execution + TTS (OUTSIDE the audio callback) ---
    def agent_worker():
        # A dedicated event loop for this worker thread (do NOT use the callback's context).
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        while not stop_event.is_set():
            try:
                item = utterance_queue.get(timeout=0.5)
            except queue.Empty:
                continue
            try:
                from backend.voice.session import voice_session_manager

                # Handle wake-word auditory greeting ("Yes, Boss?")
                if isinstance(item, str) and item == "__WAKE_GREETING__":
                    res = loop.run_until_complete(
                        voice_session_manager.handle_user_utterance("Hey Friday", speak=True, source="cli_voice", session_id="voice")
                    )
                    ans = res.get("response", "")
                    if ans:
                        print(f"Friday: {ans}\n")
                    voice_state["last_wake_time"] = time.time()
                    continue

                text = voice_engine.transcribe_chunk(item)
                if not text or not text.strip():
                    continue
                print(f"\nYou: {text}")
                res = loop.run_until_complete(
                    voice_session_manager.handle_user_utterance(text, speak=True, source="cli_voice", session_id="voice")
                )
                ans = res.get("response", "")
                if ans:
                    print(f"Friday: {ans}\n")
                voice_state["last_wake_time"] = time.time()  # Keep awake for follow-up dialogue after reply
            except Exception as ex:
                logger.error(f"[VoiceWorker] Error handling utterance: {ex}", exc_info=True)
            finally:
                utterance_queue.task_done()
        try:
            loop.close()
        except Exception:
            pass

    worker = threading.Thread(target=agent_worker, name="friday-voice-worker", daemon=True)
    worker.start()

    # --- Audio callback state (realtime thread; keep this cheap!) ---
    audio_buffer = []

    # Wake-word gating: On by default when native ONNX 'hey_friday' or openWakeWord is available.
    require_wake_word = os.getenv("FRIDAY_REQUIRE_WAKE_WORD", "true").strip().lower() in ("1", "true", "yes", "on")
    wake_detector = None
    if require_wake_word:
        detector = voice_engine.wake_word_detector if hasattr(voice_engine, "wake_word_detector") else None
        if detector is None:
            from backend.voice.wake_word import FridayWakeWordDetector
            detector = FridayWakeWordDetector()
        if getattr(detector, "is_available", False):
            wake_detector = detector
            voice_state["wake_armed"] = False
            print(f"[+] Wake-word gating enabled (models: {detector.loaded_models}). Say 'Hey Friday' to start.")
        else:
            logger.warning(
                f"[VoiceMode] FRIDAY_REQUIRE_WAKE_WORD is set but wake-word detection is unavailable: "
                f"{getattr(detector, 'unavailable_reason', 'unknown reason')}. Falling back to always-listening."
            )
            voice_state["wake_armed"] = True
            print("[!] Wake word unavailable; running in always-listening mode.")
    else:
        voice_state["wake_armed"] = True

    def audio_callback(indata, frames, time_info, status):
        nonlocal audio_buffer
        if status:
            logger.debug(f"[VoiceMode] Audio status: {status}")
        try:
            chunk = indata[:, 0].copy()
            now = time.time()

            # 1. IMMEDIATE BARGE-IN: If assistant is speaking (Kokoro TTS), ANY user voice onset halts speech!
            if voice_engine.is_speaking:
                is_speech = voice_engine.vad.process_chunk(chunk, on_speech_onset=voice_engine.on_barge_in)
                if is_speech:
                    voice_state["wake_armed"] = True
                    voice_state["last_wake_time"] = now
                    voice_state["is_recording_speech"] = True
                    audio_buffer = [chunk]
                    voice_state["silence_counter"] = 0
                return

            # 2. CONVERSATIONAL WINDOW TIMEOUT: Return to sleep after 12s of idle silence
            if wake_detector is not None and voice_state["wake_armed"]:
                if (
                    not voice_state["is_recording_speech"]
                    and not voice_engine.is_speaking
                    and (now - voice_state["last_wake_time"] > CONVERSATIONAL_WINDOW_S)
                ):
                    voice_state["wake_armed"] = False
                    print("\n[FRIDAY sleeping — say 'Hey Friday' to wake]")

            # 3. WAKE-WORD DETECTION (when sleeping / un-armed):
            if wake_detector is not None and not voice_state["wake_armed"]:
                if wake_detector.process_audio_frame(chunk):
                    voice_state["wake_armed"] = True
                    voice_state["last_wake_time"] = now
                    print("\n[Wake word detected -> ACTIVE (Barge-in ready)]")
                    try:
                        utterance_queue.put_nowait("__WAKE_GREETING__")
                    except queue.Full:
                        pass
                return

            # 4. ACTIVE SPEECH RECORDING (Silero VAD):
            is_speech = voice_engine.vad.process_chunk(chunk, on_speech_onset=voice_engine.on_barge_in)

            if is_speech:
                voice_state["is_recording_speech"] = True
                voice_state["silence_counter"] = 0
                audio_buffer.append(chunk)
                voice_state["last_wake_time"] = now
            elif voice_state["is_recording_speech"]:
                audio_buffer.append(chunk)
                voice_state["silence_counter"] += 1
                # ~450ms of trailing silence finalizes the utterance (fast conversational response).
                if voice_state["silence_counter"] > 14:
                    voice_state["is_recording_speech"] = False
                    voice_state["silence_counter"] = 0
                    if audio_buffer:
                        trimmed = audio_buffer[:-8] if len(audio_buffer) > 10 else audio_buffer
                        full_audio = np.concatenate(trimmed)
                        audio_buffer = []
                        voice_state["last_wake_time"] = time.time()
                        # Hand off to the worker WITHOUT blocking the audio thread.
                        try:
                            utterance_queue.put_nowait(full_audio)
                        except queue.Full:
                            logger.warning("[VoiceMode] Utterance queue full; dropping oldest utterance.")
        except Exception as ex:
            # Never let an exception escape the realtime callback.
            logger.debug(f"[VoiceMode] callback error: {ex}")

    # --- Mic stream with automatic recovery on device errors ---
    try:
        while not stop_event.is_set():
            try:
                with sd.InputStream(
                    device=mic_idx,
                    samplerate=sample_rate,
                    channels=1,
                    dtype="int16",
                    blocksize=block_size,
                    callback=audio_callback,
                ):
                    while not stop_event.is_set():
                        time.sleep(0.5)
            except sd.PortAudioError as pae:
                logger.error(f"[VoiceMode] Microphone/audio device error: {pae}. Retrying in 2s...")
                print("\n[!] Audio device issue detected. Attempting to recover the microphone...")
                try:
                    from backend.voice.session import recover_audio_devices
                    recover_audio_devices()
                except Exception:
                    pass
                time.sleep(2.0)
                continue
    except KeyboardInterrupt:
        print("\n\nVoice mode stopped.")
    except Exception as e:
        logger.error(f"Voice runtime error: {e}", exc_info=True)
    finally:
        stop_event.set()


def main():
    parser = argparse.ArgumentParser(description="FRIDAY AI Assistant (Renewed Stack)")
    parser.add_argument("-w", "--web", action="store_true", help="Launch FastAPI web dashboard & WebSocket server (default)")
    parser.add_argument("-t", "--text", action="store_true", help="Run in interactive CLI text mode")
    parser.add_argument("-v", "--voice", action="store_true", help="Run in real-time voice mode with Silero VAD")
    parser.add_argument("--host", type=str, default="127.0.0.1", help="Server host bind address")
    parser.add_argument("--port", type=int, default=9999, help="Server port")
    parser.add_argument("--list-mics", action="store_true", help="List all available microphones and exit")
    parser.add_argument("--mic", type=str, default=None, help="Microphone device index or name substring to use")
    args = parser.parse_args()

    if args.list_mics:
        list_microphones()
        return

    # Bound conversation-history growth on every cold start, for all modes. Without this the
    # SQLite log grows for the lifetime of the install.
    try:
        memory_store.run_maintenance()
    except Exception as e:
        logger.warning(f"Startup memory maintenance skipped: {e}")

    # Safeguard: ensure local Ollama runtime is up before serving requests
    ensure_ollama_running()

    if args.text or "-t" in sys.argv:
        run_text_mode()
    elif args.voice or "-v" in sys.argv:
        run_voice_mode(mic_device=args.mic)
    else:
        run_web_dashboard(host=args.host, port=args.port)


if __name__ == "__main__":
    main()
