import os
from types import SimpleNamespace
import unittest
from unittest import mock

import numpy as np

from backend.core.stt import SpeechToText
from backend.core.voice_runtime import VoiceRuntime, resolve_stt_env


class _FakeModel:
    def transcribe(self, audio_data, **kwargs):
        segment = SimpleNamespace(text="open chrome", avg_logprob=0.0)
        info = SimpleNamespace(language_probability=0.9)
        return [segment], info


class VoiceRuntimeTests(unittest.TestCase):
    @mock.patch.dict(
        os.environ,
        {
            "WAKE_STT_MODEL_SIZE": "tiny.en",
            "WAKE_STT_DEVICE": "cpu",
            "WAKE_STT_COMPUTE_TYPE": "int8",
            "TRIGGER_MODEL_SIZE": "legacy-wake",
            "TRIGGER_DEVICE": "cuda",
            "TRIGGER_COMPUTE_TYPE": "float16",
            "STT_MODEL_SIZE": "legacy-command",
            "STT_DEVICE": "cpu-fallback",
            "STT_COMPUTE_TYPE": "int8-fallback",
        },
        clear=False,
    )
    def test_resolve_stt_env_prefers_new_wake_over_legacy(self):
        self.assertEqual(
            resolve_stt_env("wake"),
            {
                "model_size": "tiny.en",
                "device": "cpu",
                "compute_type": "int8",
            },
        )

    @mock.patch.dict(
        os.environ,
        {
            "TRIGGER_MODEL_SIZE": "legacy-wake",
            "TRIGGER_DEVICE": "cuda",
            "TRIGGER_COMPUTE_TYPE": "float16",
            "STT_MODEL_SIZE": "legacy-command",
            "STT_DEVICE": "cpu-fallback",
            "STT_COMPUTE_TYPE": "int8-fallback",
        },
        clear=False,
    )
    def test_resolve_stt_env_falls_back_to_legacy_values(self):
        self.assertEqual(
            resolve_stt_env("wake"),
            {
                "model_size": "legacy-wake",
                "device": "cuda",
                "compute_type": "float16",
            },
        )
        self.assertEqual(
            resolve_stt_env("command"),
            {
                "model_size": "legacy-command",
                "device": "cpu-fallback",
                "compute_type": "int8-fallback",
            },
        )

    @mock.patch("backend.core.voice_runtime.SpeechToText")
    @mock.patch.dict(
        os.environ,
        {
            "WAKE_STT_MODEL_SIZE": "tiny.en",
            "WAKE_STT_DEVICE": "cpu",
            "WAKE_STT_COMPUTE_TYPE": "int8",
            "COMMAND_STT_MODEL_SIZE": "small.en",
            "COMMAND_STT_DEVICE": "cpu",
            "COMMAND_STT_COMPUTE_TYPE": "int8",
        },
        clear=False,
    )
    def test_voice_runtime_preloads_distinct_wake_and_command_instances(self, mock_stt):
        runtime = VoiceRuntime()

        self.assertIsNotNone(runtime.wake_stt)
        self.assertIsNotNone(runtime.command_stt)
        self.assertEqual(mock_stt.call_count, 3)
        self.assertEqual(
            mock_stt.call_args_list[0].kwargs,
            {
                "mode": "wake",
                "model_size": "tiny.en",
                "device": "cpu",
                "compute_type": "int8",
            },
        )
        self.assertEqual(
            mock_stt.call_args_list[1].kwargs,
            {
                "mode": "command",
                "model_size": "small.en",
                "device": "cpu",
                "compute_type": "int8",
            },
        )
        self.assertEqual(
            mock_stt.call_args_list[2].kwargs,
            {
                "mode": "command",
                "model_size": "tiny.en",
                "device": "cpu",
                "compute_type": "int8",
            },
        )

    @mock.patch("backend.core.voice_runtime.SpeechToText")
    @mock.patch.dict(os.environ, {"VOICE_WAKE_SENSITIVITY": "8"}, clear=False)
    def test_voice_runtime_uses_shared_wake_word_policy(self, mock_stt):
        class FakeWakeStt:
            def __init__(self):
                self.stopped = False

            def start_listening(self, callback, mode="wake"):
                callback("hey frieday", 0.92)

            def stop(self):
                self.stopped = True

        class FakeCommandStt:
            def stop(self):
                pass

        class FakeTinyStt:
            def stop(self):
                pass

        wake_stt = FakeWakeStt()
        mock_stt.side_effect = [wake_stt, FakeCommandStt(), FakeTinyStt()]

        runtime = VoiceRuntime()

        self.assertTrue(runtime.wait_for_trigger())
        self.assertTrue(wake_stt.stopped)


class SpeechToTextRuntimeTests(unittest.TestCase):
    def _build_stt(self):
        with mock.patch.object(SpeechToText, "_load_model", return_value=None):
            stt = SpeechToText(model_size="tiny.en", device="cpu", compute_type="int8", mode="command")
        stt.model = _FakeModel()
        return stt

    @mock.patch("backend.core.stt.analyze_transcript")
    def test_stale_transcription_job_does_not_invoke_callback_after_stop(self, mock_analyze):
        stt = self._build_stt()
        mock_analyze.return_value = SimpleNamespace(
            raw_text="open chrome",
            normalized_text="open chrome",
            should_ignore=False,
            ignore_reason=None,
            wake_word_detected=False,
        )
        callback = mock.Mock()

        session_token = stt._advance_session_token()
        job = stt._build_transcription_job(callback, session_token)
        stt.stop()
        stt._transcribe_audio(np.array([0.1, 0.2], dtype=np.float32), job)

        callback.assert_not_called()

    @mock.patch("backend.core.stt.analyze_transcript")
    def test_transcription_job_uses_captured_mode_snapshot(self, mock_analyze):
        stt = self._build_stt()
        mock_analyze.return_value = SimpleNamespace(
            raw_text="open chrome",
            normalized_text="open chrome",
            should_ignore=False,
            ignore_reason=None,
            wake_word_detected=False,
        )
        callback = mock.Mock()

        session_token = stt._advance_session_token()
        job = stt._build_transcription_job(callback, session_token)
        stt.set_mode("wake")
        stt._transcribe_audio(np.array([0.1, 0.2], dtype=np.float32), job)

        self.assertEqual(mock_analyze.call_args.kwargs["mode"], "command")
        callback.assert_called_once_with("open chrome", 1.0)
