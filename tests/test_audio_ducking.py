import sys
import unittest
from types import SimpleNamespace
from unittest import mock

from backend.utils import audio_ducking


class _FakeRegistryKey:
    def __init__(self, values):
        self.values = values

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


class AudioDuckingTests(unittest.TestCase):
    def test_non_windows_is_noop(self):
        with mock.patch.object(audio_ducking.os, "name", "posix"):
            self.assertFalse(audio_ducking.disable_windows_audio_ducking())

    def test_windows_preference_is_written_and_broadcast(self):
        values = {}
        fake_key = _FakeRegistryKey(values)

        def query_value(_key, name):
            if name not in values:
                raise FileNotFoundError
            return values[name], fake_winreg.REG_DWORD

        def set_value(_key, name, _reserved, _value_type, value):
            values[name] = value

        fake_winreg = SimpleNamespace(
            HKEY_CURRENT_USER=object(),
            KEY_READ=1,
            KEY_SET_VALUE=2,
            REG_DWORD=4,
            CreateKeyEx=mock.Mock(return_value=fake_key),
            QueryValueEx=mock.Mock(side_effect=query_value),
            SetValueEx=mock.Mock(side_effect=set_value),
        )

        with (
            mock.patch.object(audio_ducking.os, "name", "nt"),
            mock.patch.dict(sys.modules, {"winreg": fake_winreg}),
            mock.patch("backend.utils.audio_ducking._broadcast_audio_policy_change") as broadcast,
        ):
            self.assertTrue(audio_ducking.disable_windows_audio_ducking())

        self.assertEqual(
            values["UserDuckingPreference"],
            audio_ducking.DUCKING_PREFERENCE_DO_NOTHING,
        )
        broadcast.assert_called_once()


if __name__ == "__main__":
    unittest.main()
