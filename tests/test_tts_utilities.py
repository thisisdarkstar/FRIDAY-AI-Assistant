import asyncio
import os
import threading
import time
import unittest
from unittest import mock

from backend.core.tts import (
    EdgeTTSProvider,
    PiperProvider,
    SpeechManager,
    SpeechRequest,
    clean_for_tts,
    prepare_text_for_tts,
    resolve_provider_order,
    speak,
    voice_context,
)
from backend.utils.voices import get_voice_profile


class TTSUtilityTests(unittest.TestCase):
    def test_clean_for_tts_strips_markdown_and_urls(self):
        raw = "# Title\nVisit https://example.com\n- item\n`code`\nNormal text"
        cleaned = clean_for_tts(raw)
        self.assertNotIn("https://", cleaned)
        self.assertNotIn("`code`", cleaned)
        self.assertIn("Title", cleaned)
        self.assertIn("Normal text", cleaned)

    def test_speak_uses_request_voice_context(self):
        request = SpeechRequest(text="hello", voice_id="emma", provider_preference=None)

        with mock.patch("backend.core.tts._speech_manager.enqueue", return_value=[request]) as enqueue:
            with voice_context("emma"):
                speak("hello")

        enqueue.assert_called_once_with("hello", "emma", provider=None)

    @mock.patch("backend.core.tts.PiperProvider.is_available", return_value=True)
    @mock.patch.dict(os.environ, {"TTS_PROVIDER": "piper", "TTS_ENABLE_EDGE_FALLBACK": "0"}, clear=False)
    def test_provider_order_defaults_to_local_only(self, _mock_piper):
        self.assertEqual(resolve_provider_order(), ["piper"])

    @mock.patch("backend.core.tts.PiperProvider.is_available", return_value=True)
    @mock.patch.dict(os.environ, {"TTS_PROVIDER": "piper", "TTS_ENABLE_EDGE_FALLBACK": "1"}, clear=False)
    def test_provider_order_can_enable_edge_fallback(self, _mock_piper):
        self.assertEqual(resolve_provider_order(), ["piper", "edge_fallback"])

    @mock.patch.dict(os.environ, {"TTS_PROVIDER": "edge_fallback"}, clear=False)
    def test_provider_order_can_force_edge(self):
        self.assertEqual(resolve_provider_order(), ["edge_fallback"])

    @mock.patch("backend.core.tts.PiperProvider.is_available", return_value=False)
    @mock.patch.dict(os.environ, {"TTS_PROVIDER": "piper", "TTS_ENABLE_EDGE_FALLBACK": "0"}, clear=False)
    def test_provider_order_auto_falls_back_when_piper_missing(self, _mock_piper):
        self.assertEqual(resolve_provider_order(), ["piper", "edge_fallback"])

    def test_speak_accepts_legacy_gender_keyword(self):
        with mock.patch("backend.core.tts._speech_manager.enqueue", return_value=[mock.Mock(done_event=mock.Mock())]) as mock_enqueue:
            speak("Hello Boss", gender="female")

        mock_enqueue.assert_called_once()

    def test_prepare_text_for_tts_summarizes_plan_output(self):
        text = "## Plan: Business App Catalogue\n\n### Steps\n1. Build it\n\n---\n*Plan saved to `C:/tmp/plan.md`*"
        self.assertEqual(
            prepare_text_for_tts(text),
            "The plan is complete and has been saved.",
        )

    def test_prepare_text_for_tts_summarizes_saved_code_output(self):
        text = "Done - saved to `app.js`.\n\n```js\nconsole.log('hi')\n```"
        self.assertEqual(
            prepare_text_for_tts(text),
            "Done. I have generated the code and saved the file.",
        )

    def test_prepare_text_for_tts_summarizes_code_preview_without_save_footer(self):
        text = "Here is the generated code:\n\n```python\ndef hello():\n    return 'hi'\n```"
        self.assertEqual(
            prepare_text_for_tts(text),
            "The code is ready. Say 'read the full response' if you'd like to hear the details.",
        )

    def test_prepare_text_for_tts_summarizes_raw_code_like_text(self):
        text = "def hello():\n    print('hi')\n\nif __name__ == '__main__':\n    hello()\n"
        self.assertEqual(
            prepare_text_for_tts(text),
            "The code is ready. Say 'read the full response' if you'd like to hear the details.",
        )

    def test_prepare_text_for_tts_summarizes_download_path_response(self):
        text = r"Downloaded wp4582618.jpg to C:\Users\demo2\Downloads\Friday\wp4582618.jpg."
        self.assertEqual(
            prepare_text_for_tts(text),
            "Downloaded wp4582618.jpg.",
        )

    def test_prepare_text_for_tts_summarizes_search_result_lists(self):
        text = "Search results:\n1. First result\n2. Second result\n3. Third result"
        result = prepare_text_for_tts(text)
        self.assertIn("I found 3 results", result)
        self.assertIn("First result", result)
        self.assertIn("read the full response", result)

    def test_piper_cache_hit_bypasses_generation(self):
        provider = PiperProvider()
        request = SpeechRequest(text="cached", voice_id="friday", provider_preference=None)
        voice_profile = get_voice_profile("friday")
        cache_path = provider._cache_path(request, voice_profile)

        with mock.patch.object(provider, "_find_executable", return_value="piper.exe"), \
             mock.patch("backend.core.tts.os.path.exists", return_value=True), \
             mock.patch("backend.core.tts.os.path.getsize", return_value=128), \
             mock.patch.object(provider, "_generate_via_persistent_session") as mock_persistent, \
             mock.patch.object(provider, "_generate_one_off") as mock_one_off:
            output = provider.generate(request, voice_profile)

        self.assertEqual(output, cache_path)
        mock_persistent.assert_not_called()
        mock_one_off.assert_not_called()

    def test_piper_reuses_persistent_session_for_same_voice(self):
        provider = PiperProvider()
        request = SpeechRequest(text="hello", voice_id="friday", provider_preference=None)
        voice_profile = get_voice_profile("friday")

        class _Proc:
            def poll(self):
                return None

        class _Session:
            def __init__(self):
                self.process = _Proc()
                self.ever_succeeded = True
                self.calls = 0

            def synthesize_to_file(self, text, output_file, timeout):
                self.calls += 1

            def close(self):
                pass

        session = _Session()
        with mock.patch.object(provider, "_start_persistent_session", return_value=session) as mock_start:
            ok_first = provider._generate_via_persistent_session("piper.exe", request, voice_profile, "one.wav")
            ok_second = provider._generate_via_persistent_session("piper.exe", request, voice_profile, "two.wav")

        self.assertTrue(ok_first)
        self.assertTrue(ok_second)
        self.assertEqual(session.calls, 2)
        mock_start.assert_called_once()

    def test_piper_restarts_persistent_session_after_failure(self):
        provider = PiperProvider()
        request = SpeechRequest(text="hello", voice_id="friday", provider_preference=None)
        voice_profile = get_voice_profile("friday")

        class _Proc:
            def poll(self):
                return None

        class _FailingSession:
            def __init__(self):
                self.process = _Proc()
                self.ever_succeeded = True

            def synthesize_to_file(self, text, output_file, timeout):
                raise RuntimeError("broken pipe")

            def close(self):
                pass

        class _RecoveredSession:
            def __init__(self):
                self.process = _Proc()
                self.ever_succeeded = False
                self.calls = 0

            def synthesize_to_file(self, text, output_file, timeout):
                self.calls += 1

            def close(self):
                pass

        provider._persistent_key = provider._persistent_key_for("piper.exe", voice_profile)
        provider._persistent_session = _FailingSession()
        recovered = _RecoveredSession()

        with mock.patch.object(provider, "_start_persistent_session", return_value=recovered) as mock_start:
            ok = provider._generate_via_persistent_session("piper.exe", request, voice_profile, "recover.wav")

        self.assertTrue(ok)
        self.assertEqual(recovered.calls, 1)
        mock_start.assert_called_once()

    def test_edge_provider_uses_supplied_event_loop(self):
        provider = EdgeTTSProvider()
        request = SpeechRequest(text="hello", voice_id="aria", provider_preference="edge_fallback")
        voice_profile = get_voice_profile("aria")
        real_loop = asyncio.new_event_loop()
        loop = mock.Mock()
        call_count = {"value": 0}

        def _run(coro):
            call_count["value"] += 1
            return real_loop.run_until_complete(coro)

        loop.run_until_complete.side_effect = _run

        with mock.patch("backend.core.tts.os.path.exists", return_value=False), \
             mock.patch("backend.core.tts.os.path.getsize", return_value=0), \
             mock.patch("backend.core.tts.edge_tts.Communicate") as mock_communicate:
            mock_communicate.return_value.save = mock.AsyncMock()
            provider.generate(request, voice_profile, event_loop=loop)
            provider.generate(request, voice_profile, event_loop=loop)

        real_loop.close()
        self.assertEqual(call_count["value"], 2)
        loop.close.assert_not_called()

    def test_generation_worker_reuses_same_event_loop(self):
        manager = SpeechManager()
        loop_ids = []
        output_path = __file__

        class _FakeProvider:
            def is_available(self):
                return True

            def generate(self, request, voice_profile, event_loop=None):
                loop_ids.append(id(event_loop))
                return output_path

        manager._providers = {"edge_fallback": _FakeProvider()}
        manager._playback_queue.put = mock.Mock()

        requests = [
            SpeechRequest(text="hello", voice_id="aria", provider_preference="edge_fallback"),
            SpeechRequest(text="world", voice_id="aria", provider_preference="edge_fallback"),
        ]

        with mock.patch("backend.core.tts.resolve_provider_order", return_value=["edge_fallback"]):
            worker = threading.Thread(target=manager._generation_worker, daemon=True)
            worker.start()
            for request in requests:
                manager._generation_queue.put(request)

            manager._generation_queue.join()

        self.assertEqual(len(loop_ids), 2)
        self.assertEqual(len(set(loop_ids)), 1)

    def test_stop_current_cancels_generation_in_progress(self):
        manager = SpeechManager()
        request = SpeechRequest(text="hello", voice_id="aria", provider_preference="edge_fallback")

        with manager._lock:
            manager._current_generation_request = request

        manager.stop_current()

        self.assertTrue(request.cancel_event.is_set())
        self.assertTrue(request.done_event.is_set())

    def test_status_stays_playing_while_next_chunk_generates(self):
        manager = SpeechManager()
        previous = SpeechRequest(text="first chunk finished", voice_id="aria", provider_preference=None)
        current_generation = SpeechRequest(text="next chunk generating", voice_id="aria", provider_preference=None)

        with manager._lock:
            manager._previous_request_text = previous.text
            manager._current_generation_request = current_generation

        status = manager.get_status()

        self.assertTrue(status["playing"])
        self.assertEqual(status["queued"], 1)
        self.assertIn(previous.text, status["echo_reference_text"])
        self.assertIn(current_generation.text, status["echo_reference_text"])

    @mock.patch("backend.core.tts.pygame.mixer.get_init", return_value=True)
    def test_play_file_ignores_stale_completion_event_while_music_busy(self, _mock_get_init):
        manager = SpeechManager()
        request = SpeechRequest(text="hello there", voice_id="aria", provider_preference="edge_fallback")
        request.audio_path = "fake.wav"

        class _FakePlaybackEvent:
            def __init__(self):
                self.wait_calls = 0
                self.clear_calls = 0

            def clear(self):
                self.clear_calls += 1

            def wait(self, timeout=None):
                self.wait_calls += 1
                return True

        fake_event = _FakePlaybackEvent()
        manager._playback_complete_event = fake_event

        with mock.patch("backend.core.tts.os.path.exists", return_value=True), \
             mock.patch("backend.core.tts.os.path.getsize", return_value=128), \
             mock.patch("backend.core.tts.pygame.mixer.music.get_busy", side_effect=[False, True, False]), \
             mock.patch("backend.core.tts.pygame.mixer.music.load") as mock_load, \
             mock.patch("backend.core.tts.pygame.mixer.music.play") as mock_play:
            manager._play_file(request)

        mock_load.assert_called_once_with("fake.wav")
        mock_play.assert_called_once()
        self.assertEqual(fake_event.wait_calls, 2)

    @mock.patch("backend.core.tts.pygame.mixer.get_init", return_value=True)
    def test_barge_in_hold_pauses_and_resumes_same_request(self, _mock_get_init):
        manager = SpeechManager()
        request = SpeechRequest(text="hello there", voice_id="aria", provider_preference="edge_fallback")

        with manager._lock:
            manager._current_request = request
            manager._current_text = request.text
            manager._playing_event.set()

        with mock.patch.object(manager, "get_status", wraps=manager.get_status) as _wrapped_status, \
             mock.patch("backend.core.tts.pygame.mixer.music.pause") as mock_pause, \
             mock.patch("backend.core.tts.pygame.mixer.music.unpause") as mock_unpause:
            status = manager.request_barge_in_hold(hold_ms=30)
            self.assertTrue(status["playing"])
            self.assertTrue(status["barge_in_active"])
            mock_pause.assert_called_once()

            deadline = time.time() + 0.3
            while mock_unpause.call_count == 0 and time.time() < deadline:
                time.sleep(0.01)

            self.assertEqual(mock_unpause.call_count, 1)
            self.assertFalse(manager.get_status()["barge_in_active"])

        manager.stop_current()

    @mock.patch("backend.core.tts.pygame.mixer.get_init", return_value=True)
    def test_repeated_barge_in_extends_hold_without_stacking_timers(self, _mock_get_init):
        manager = SpeechManager()
        request = SpeechRequest(text="hello there", voice_id="aria", provider_preference="edge_fallback")

        with manager._lock:
            manager._current_request = request
            manager._current_text = request.text
            manager._playing_event.set()

        created_timers = []

        class _FakeTimer:
            def __init__(self, interval, callback, args=None, kwargs=None):
                self.interval = interval
                self.callback = callback
                self.args = args or ()
                self.kwargs = kwargs or {}
                self.cancelled = False
                self.started = False
                self.daemon = False
                created_timers.append(self)

            def start(self):
                self.started = True

            def cancel(self):
                self.cancelled = True

        with mock.patch("backend.core.tts.threading.Timer", side_effect=_FakeTimer), \
             mock.patch("backend.core.tts.pygame.mixer.music.pause"):
            manager.request_barge_in_hold(hold_ms=90)
            manager.request_barge_in_hold(hold_ms=90)

        self.assertEqual(len(created_timers), 2)
        self.assertTrue(created_timers[0].started)
        self.assertTrue(created_timers[0].cancelled)
        self.assertTrue(created_timers[1].started)
        self.assertFalse(created_timers[1].cancelled)

        manager.stop_current()

    @mock.patch("backend.core.tts.pygame.mixer.get_init", return_value=True)
    def test_stop_current_during_barge_in_prevents_resume(self, _mock_get_init):
        manager = SpeechManager()
        request = SpeechRequest(text="hello there", voice_id="aria", provider_preference="edge_fallback")

        with manager._lock:
            manager._current_request = request
            manager._current_text = request.text
            manager._playing_event.set()

        with mock.patch("backend.core.tts.pygame.mixer.music.pause"), \
             mock.patch("backend.core.tts.pygame.mixer.music.unpause") as mock_unpause, \
             mock.patch("backend.core.tts.pygame.mixer.music.stop"), \
             mock.patch("backend.core.tts.pygame.mixer.music.unload"):
            manager.request_barge_in_hold(hold_ms=40)
            manager.stop_current()
            time.sleep(0.08)

        self.assertEqual(mock_unpause.call_count, 0)
        self.assertFalse(manager.get_status()["barge_in_active"])


if __name__ == "__main__":
    unittest.main()
