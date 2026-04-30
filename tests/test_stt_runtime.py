from types import SimpleNamespace
import os
import unittest
from unittest import mock

import numpy as np

from backend.core.stt import SpeechToText


_STT_ENV_KEYS = [
    "STT_SILENCE_THRESHOLD_MS",
    "STT_MIN_RECORDING_MS",
    "STT_SHORT_RECORDING_MS",
    "STT_MAX_RECORDING_MS",
    "STT_PRE_ROLL_FRAMES",
    "STT_BEAM_SIZE",
    "STT_BEST_OF",
    "STT_CONFIDENCE_THRESHOLD",
    "STT_ENERGY_GATE",
    "STT_NOISE_MULTIPLIER",
    "STT_VAD_TARGET_RMS",
    "STT_VAD_MAX_GAIN",
    "STT_SPEECH_START_FRAMES",
    "STT_NO_SPEECH_THRESHOLD",
    "STT_MAX_NEW_TOKENS",
    "STT_TEMPERATURE",
    "STT_INITIAL_PROMPT",
    "STT_HOTWORDS",
    "COMMAND_STT_SILENCE_THRESHOLD_MS",
    "COMMAND_STT_MIN_RECORDING_MS",
    "COMMAND_STT_SHORT_RECORDING_MS",
    "COMMAND_STT_MAX_RECORDING_MS",
    "COMMAND_STT_PRE_ROLL_FRAMES",
    "COMMAND_STT_BEAM_SIZE",
    "COMMAND_STT_BEST_OF",
    "COMMAND_STT_CONFIDENCE_THRESHOLD",
    "COMMAND_STT_ENERGY_GATE",
    "COMMAND_STT_NOISE_MULTIPLIER",
    "COMMAND_STT_VAD_TARGET_RMS",
    "COMMAND_STT_VAD_MAX_GAIN",
    "COMMAND_STT_SPEECH_START_FRAMES",
    "COMMAND_STT_NO_SPEECH_THRESHOLD",
    "COMMAND_STT_MAX_NEW_TOKENS",
    "COMMAND_STT_TEMPERATURE",
    "COMMAND_STT_INITIAL_PROMPT",
    "COMMAND_STT_HOTWORDS",
]


def _blank_stt_env():
    return {key: "" for key in _STT_ENV_KEYS}


class _FakeModel:
    def __init__(self, *, text="open chrome", avg_logprob=0.0, no_speech_prob=None):
        self.text = text
        self.avg_logprob = avg_logprob
        self.no_speech_prob = no_speech_prob
        self.calls = []

    def transcribe(self, audio_data, **kwargs):
        self.calls.append({"audio_data": audio_data.copy(), "kwargs": kwargs})
        segment = SimpleNamespace(text=self.text, avg_logprob=self.avg_logprob)
        if self.no_speech_prob is not None:
            segment.no_speech_prob = self.no_speech_prob
        info = SimpleNamespace(language_probability=0.9)
        return [segment], info


class SpeechToTextRuntimeTests(unittest.TestCase):
    def _build_stt(self, *, fake_model=None):
        with mock.patch.object(SpeechToText, "_load_model", return_value=None):
            stt = SpeechToText(model_size="tiny.en", device="cpu", compute_type="int8", mode="command")
        stt.model = fake_model or _FakeModel()
        return stt

    @mock.patch("backend.core.stt.analyze_transcript")
    def test_stale_transcription_job_does_not_invoke_callback_after_stop(self, mock_analyze):
        with mock.patch.dict(os.environ, _blank_stt_env(), clear=False):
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
        with mock.patch.dict(os.environ, _blank_stt_env(), clear=False):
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

    @mock.patch("backend.core.stt.analyze_transcript")
    def test_command_transcription_uses_fast_prompted_decode_settings(self, mock_analyze):
        with mock.patch.dict(os.environ, _blank_stt_env(), clear=False):
            fake_model = _FakeModel()
            stt = self._build_stt(fake_model=fake_model)
        mock_analyze.return_value = SimpleNamespace(
            raw_text="open chrome",
            normalized_text="open chrome",
            should_ignore=False,
            ignore_reason=None,
            wake_word_detected=False,
        )

        session_token = stt._advance_session_token()
        job = stt._build_transcription_job(mock.Mock(), session_token)
        stt._transcribe_audio(np.array([0.1, 0.2], dtype=np.float32), job)

        kwargs = fake_model.calls[0]["kwargs"]
        self.assertEqual(kwargs["beam_size"], 3)
        self.assertEqual(kwargs["best_of"], 3)
        self.assertFalse(kwargs["condition_on_previous_text"])
        self.assertFalse(kwargs["vad_filter"])
        self.assertFalse(kwargs["word_timestamps"])
        self.assertTrue(kwargs["without_timestamps"])
        self.assertEqual(kwargs["no_speech_threshold"], 0.55)
        self.assertEqual(kwargs["max_new_tokens"], 96)
        self.assertEqual(kwargs["temperature"], 0.0)
        self.assertIn("Friday", kwargs["initial_prompt"])
        self.assertIn("Chrome", kwargs["hotwords"])

    @mock.patch("backend.core.stt.analyze_transcript")
    @mock.patch.dict(
        os.environ,
        {
            **_blank_stt_env(),
            "COMMAND_STT_INITIAL_PROMPT": "Friday controls VS Code and terminal.",
            "COMMAND_STT_HOTWORDS": "Friday VS Code terminal pytest",
            "COMMAND_STT_MAX_NEW_TOKENS": "24",
            "COMMAND_STT_TEMPERATURE": "0.0,0.2",
        },
        clear=False,
    )
    def test_command_transcription_honors_mode_specific_decode_overrides(self, mock_analyze):
        fake_model = _FakeModel()
        stt = self._build_stt(fake_model=fake_model)
        mock_analyze.return_value = SimpleNamespace(
            raw_text="open chrome",
            normalized_text="open chrome",
            should_ignore=False,
            ignore_reason=None,
            wake_word_detected=False,
        )

        session_token = stt._advance_session_token()
        job = stt._build_transcription_job(mock.Mock(), session_token)
        stt._transcribe_audio(np.array([0.1, 0.2], dtype=np.float32), job)

        kwargs = fake_model.calls[0]["kwargs"]
        self.assertEqual(kwargs["initial_prompt"], "Friday controls VS Code and terminal.")
        self.assertEqual(kwargs["hotwords"], "Friday VS Code terminal pytest")
        self.assertEqual(kwargs["max_new_tokens"], 24)
        self.assertEqual(kwargs["temperature"], [0.0, 0.2])

    def test_command_mode_has_short_utterance_gate_for_single_word_commands(self):
        with mock.patch.dict(os.environ, _blank_stt_env(), clear=False):
            stt = self._build_stt()

        self.assertEqual(stt.min_speech_frames, 10)
        self.assertEqual(stt.short_speech_frames, 3)
        self.assertTrue(stt._has_enough_speech_for_transcription(3))
        self.assertFalse(stt._has_enough_speech_for_transcription(2))
        self.assertTrue(stt._should_flush_utterance(3, stt.silence_threshold_frames, 3))
        self.assertTrue(stt._should_discard_short_utterance(2, stt.silence_threshold_frames))

    @mock.patch("backend.core.stt.analyze_transcript")
    def test_confirmation_single_words_reach_callback_even_when_noise_filter_marks_them_short(self, mock_analyze):
        with mock.patch.dict(os.environ, _blank_stt_env(), clear=False):
            stt = self._build_stt(fake_model=_FakeModel(text="yes"))
        callback = mock.Mock()
        mock_analyze.return_value = SimpleNamespace(
            raw_text="yes",
            normalized_text="yes",
            should_ignore=True,
            ignore_reason="single_word_noise",
            wake_word_detected=False,
        )

        session_token = stt._advance_session_token()
        job = stt._build_transcription_job(callback, session_token)
        stt._transcribe_audio(np.array([0.1, 0.2], dtype=np.float32), job)

        callback.assert_called_once_with("yes", 1.0)

    @mock.patch("backend.core.stt.analyze_transcript")
    def test_unknown_single_word_noise_still_stays_filtered(self, mock_analyze):
        with mock.patch.dict(os.environ, _blank_stt_env(), clear=False):
            stt = self._build_stt(fake_model=_FakeModel(text="banana"))
        callback = mock.Mock()
        mock_analyze.return_value = SimpleNamespace(
            raw_text="banana",
            normalized_text="banana",
            should_ignore=True,
            ignore_reason="single_word_noise",
            wake_word_detected=False,
        )

        session_token = stt._advance_session_token()
        job = stt._build_transcription_job(callback, session_token)
        stt._transcribe_audio(np.array([0.1, 0.2], dtype=np.float32), job)

        callback.assert_not_called()

    def test_vad_skips_near_silence_before_webrtcvad_call(self):
        with mock.patch.dict(os.environ, _blank_stt_env(), clear=False):
            stt = self._build_stt()
        stt.vad = mock.Mock()

        block = np.zeros((stt.frames_per_block, 1), dtype=np.float32)

        self.assertFalse(stt._is_speech_block(block))
        stt.vad.is_speech.assert_not_called()

    def test_confidence_penalizes_no_speech_probability(self):
        stt = self._build_stt(fake_model=_FakeModel(no_speech_prob=0.4))
        segments = [SimpleNamespace(avg_logprob=0.0, no_speech_prob=0.4)]

        self.assertAlmostEqual(stt._estimate_confidence(segments, SimpleNamespace()), 0.6)
