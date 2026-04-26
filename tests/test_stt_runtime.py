from types import SimpleNamespace
import unittest
from unittest import mock

import numpy as np

from backend.core.stt import SpeechToText


class _FakeModel:
    def transcribe(self, audio_data, **kwargs):
        segment = SimpleNamespace(text="open chrome", avg_logprob=0.0)
        info = SimpleNamespace(language_probability=0.9)
        return [segment], info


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
