from __future__ import annotations

from backend.utils import audio_ducking


class _FakeKey:
    def __init__(self, registry: dict[str, int]) -> None:
        self.registry = registry

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False


class _FakeWinReg:
    HKEY_CURRENT_USER = object()
    REG_DWORD = 4

    def __init__(self, registry: dict[str, int]) -> None:
        self.registry = registry

    def CreateKey(self, _root, _path):
        return _FakeKey(self.registry)

    def QueryValueEx(self, key, name):
        if name not in key.registry:
            raise FileNotFoundError(name)
        return key.registry[name], self.REG_DWORD

    def SetValueEx(self, key, name, _reserved, _value_type, value):
        key.registry[name] = value


def test_windows_audio_ducking_guard_sets_do_nothing(monkeypatch) -> None:
    registry: dict[str, int] = {}
    fake_winreg = _FakeWinReg(registry)

    monkeypatch.setattr(audio_ducking.os, "name", "nt", raising=False)
    monkeypatch.setitem(__import__("sys").modules, "winreg", fake_winreg)

    result = audio_ducking.ensure_windows_audio_ducking_disabled()

    assert result["success"] is True
    assert result["changed"] is True
    assert registry["UserDuckingPreference"] == 3


def test_windows_audio_ducking_guard_respects_env_opt_out(monkeypatch) -> None:
    monkeypatch.setenv("FRIDAY_DISABLE_WINDOWS_AUDIO_DUCKING", "0")

    result = audio_ducking.ensure_windows_audio_ducking_disabled()

    assert result == {"success": True, "skipped": True, "reason": "disabled_by_env"}
