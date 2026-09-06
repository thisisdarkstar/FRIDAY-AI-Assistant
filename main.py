"""
FRIDAY AI - Main Entrypoint (Renewed Open-Source Architecture)
Supports:
  -w : Modern FastAPI Web Dashboard & WebSocket Server
  -t : Text CLI Mode with SQLite Semantic Memory
  -v : Real-time Voice Mode with Silero VAD v5, STT, and TTS with Barge-In
  -u : Desktop GUI Mode
"""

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

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("FRIDAY")


def run_web_dashboard(host: str = "127.0.0.1", port: int = 9999):
    """Run the modern FastAPI Web Dashboard & WebSocket Server."""
    print("\n" + "=" * 55)
    print("  FRIDAY AI - ASYNC CORE SERVER & DASHBOARD")
    print("=" * 55)
    print(f"\n[+] Starting FastAPI server on http://{host}:{port}")
    print(f"[+] WebSockets enabled on ws://{host}:{port}/ws")
    print("[+] Press Ctrl+C to stop.\n")
    
    # Auto open browser
    try:
        import webbrowser
        webbrowser.open(f"http://{host}:{port}")
    except Exception:
        pass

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


def run_voice_mode():
    """Run FRIDAY with real-time audio capture, Silero VAD, STT, and TTS."""
    print("\n" + "=" * 55)
    print("  FRIDAY AI - REAL-TIME VOICE MODE")
    print("=" * 55)
    print("Silero VAD v5 + faster-whisper STT + Barge-In active.")
    print("Listening through microphone... (Press Ctrl+C to stop)\n")

    try:
        import sounddevice as sd
        import numpy as np

        sample_rate = 16000
        block_size = 512  # 32ms chunks for low-latency VAD

        audio_buffer = []
        is_recording_speech = False
        silence_counter = 0

        def audio_callback(indata, frames, time_info, status):
            nonlocal is_recording_speech, silence_counter, audio_buffer
            
            chunk = indata[:, 0].copy()
            # Feed 32ms chunk to Silero VAD
            is_speech = voice_engine.vad.process_chunk(chunk, on_speech_onset=voice_engine.on_barge_in)

            if is_speech:
                is_recording_speech = True
                silence_counter = 0
                audio_buffer.append(chunk)
            elif is_recording_speech:
                audio_buffer.append(chunk)
                silence_counter += 1
                # If ~1 second of silence after speech, finalize utterance
                if silence_counter > 30:
                    is_recording_speech = False
                    silence_counter = 0
                    if audio_buffer:
                        full_audio = np.concatenate(audio_buffer)
                        audio_buffer = []
                        
                        # Transcribe utterance
                        text = voice_engine.transcribe_chunk(full_audio)
                        if text.strip():
                            print(f"\nYou: {text}")
                            # Execute agent
                            res = asyncio.run(friday_agent.run_step(text))
                            ans = res.get("response", "")
                            print(f"Friday: {ans}\n")
                            # Speak answer
                            voice_engine.speak(ans)

        with sd.InputStream(samplerate=sample_rate, channels=1, dtype='int16', blocksize=block_size, callback=audio_callback):
            while True:
                time.sleep(0.5)

    except KeyboardInterrupt:
        print("\n\nVoice mode stopped.")
    except Exception as e:
        logger.error(f"Voice runtime error: {e}", exc_info=True)


def main():
    parser = argparse.ArgumentParser(description="FRIDAY AI Assistant (Renewed Stack)")
    parser.add_argument("-w", "--web", action="store_true", help="Launch FastAPI web dashboard & WebSocket server (default)")
    parser.add_argument("-t", "--text", action="store_true", help="Run in interactive CLI text mode")
    parser.add_argument("-v", "--voice", action="store_true", help="Run in real-time voice mode with Silero VAD")
    parser.add_argument("--host", type=str, default="127.0.0.1", help="Server host bind address")
    parser.add_argument("--port", type=int, default=9999, help="Server port")
    args = parser.parse_args()

    if args.text or "-t" in sys.argv:
        run_text_mode()
    elif args.voice or "-v" in sys.argv:
        run_voice_mode()
    else:
        run_web_dashboard(host=args.host, port=args.port)


if __name__ == "__main__":
    main()
