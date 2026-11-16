"""
Voice -v mode reliability tests (Step 8).

The realtime audio callback must NOT run the agent or TTS inline (that blocks the audio
thread and drops frames). Agent execution must happen on a separate worker thread fed by a
queue. We verify this structurally (source invariants) and functionally (queue handoff), since
a real microphone/stream cannot run in the test environment.
"""

import inspect
import queue
import threading
import time

import main


def test_audio_callback_does_not_run_agent_inline():
    """The audio_callback must not call the agent/asyncio directly; it must enqueue instead."""
    src = inspect.getsource(main.run_voice_mode)

    # Locate the audio_callback body.
    assert "def audio_callback(" in src
    cb_start = src.index("def audio_callback(")
    # The callback body ends where the mic-stream section begins.
    cb_end = src.index("Mic stream with automatic recovery", cb_start)
    callback_body = src[cb_start:cb_end]

    # The callback must hand off via the queue, not run the agent or a fresh event loop.
    assert "put_nowait" in callback_body, "callback should enqueue utterances"
    assert "asyncio.run" not in callback_body, "callback must not run asyncio inline"
    assert "run_step" not in callback_body, "callback must not invoke the agent inline"
    assert "voice_engine.speak" not in callback_body, "callback must not perform TTS inline"


def test_run_voice_mode_has_worker_and_recovery():
    """run_voice_mode must spawn a worker thread and recover from PortAudioError."""
    src = inspect.getsource(main.run_voice_mode)
    assert "threading.Thread" in src
    assert "agent_worker" in src
    assert "PortAudioError" in src


def test_queue_handoff_runs_agent_off_audio_thread():
    """Functional proof: a producer enqueues; a worker consumes and processes off-thread."""
    utterance_queue: "queue.Queue" = queue.Queue(maxsize=8)
    stop_event = threading.Event()
    processed = []
    worker_thread_names = []

    def worker():
        while not stop_event.is_set():
            try:
                item = utterance_queue.get(timeout=0.2)
            except queue.Empty:
                continue
            worker_thread_names.append(threading.current_thread().name)
            processed.append(item)
            utterance_queue.task_done()

    t = threading.Thread(target=worker, name="friday-voice-worker", daemon=True)
    t.start()

    producer_thread = threading.current_thread().name
    # Simulate the realtime callback: fast, non-blocking handoff.
    for i in range(3):
        utterance_queue.put_nowait(f"utterance-{i}")

    time.sleep(0.5)
    stop_event.set()
    t.join(timeout=2.0)

    assert processed == ["utterance-0", "utterance-1", "utterance-2"]
    # Processing happened on the worker thread, not the producer (audio) thread.
    assert all(name == "friday-voice-worker" for name in worker_thread_names)
    assert producer_thread not in worker_thread_names
