import os
import unittest
from unittest import mock

from backend.core.voice_runtime import VoiceRuntime, resolve_stt_env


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
        self.assertEqual(mock_stt.call_count, 2)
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
