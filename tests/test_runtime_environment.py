from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
import sys
import types

from backend.tools import automation, system
from backend.utils import app_window, audio_ducking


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


class _FakePytesseract:
    def __init__(self):
        self.pytesseract = SimpleNamespace(tesseract_cmd="tesseract")


class FakeVolume:
    def __init__(self, scalar=0.5):
        self.scalar = scalar
        self.muted = None

    def GetMasterVolumeLevelScalar(self):
        return self.scalar

    def SetMasterVolumeLevelScalar(self, scalar, _event_context):
        self.scalar = scalar

    def SetMute(self, muted, _event_context):
        self.muted = muted


class EndpointVolumeSpeaker:
    def __init__(self, volume):
        self.EndpointVolume = volume


class LegacyEndpoint:
    def __init__(self, volume):
        self.volume = volume
        self.queried_interface = None

    def QueryInterface(self, interface):
        self.queried_interface = interface
        return self.volume


class LegacySpeaker:
    def __init__(self, endpoint):
        self.endpoint = endpoint
        self.activate_args = None

    def Activate(self, iid, clsctx, event_context):
        self.activate_args = (iid, clsctx, event_context)
        return self.endpoint


def install_fake_pycaw(monkeypatch, speaker):
    class FakeAudioUtilities:
        @staticmethod
        def GetSpeakers():
            return speaker

    class FakeIAudioEndpointVolume:
        _iid_ = "fake-endpoint-volume-iid"

    pycaw_package = types.ModuleType("pycaw")
    pycaw_module = types.ModuleType("pycaw.pycaw")
    pycaw_module.AudioUtilities = FakeAudioUtilities
    pycaw_module.IAudioEndpointVolume = FakeIAudioEndpointVolume

    comtypes_module = types.ModuleType("comtypes")
    comtypes_module.CLSCTX_ALL = 23

    monkeypatch.setitem(sys.modules, "pycaw", pycaw_package)
    monkeypatch.setitem(sys.modules, "pycaw.pycaw", pycaw_module)
    monkeypatch.setitem(sys.modules, "comtypes", comtypes_module)
    monkeypatch.setattr(system, "IS_WINDOWS", True)
    monkeypatch.setattr(system, "IS_MAC", False)

    return FakeIAudioEndpointVolume


def test_browser_command_includes_audio_ducking_safe_flag(monkeypatch, tmp_path):
    chrome = tmp_path / "chrome.exe"
    chrome.write_text("", encoding="utf-8")
    monkeypatch.setattr(app_window, "CHROME_PATH", chrome)
    monkeypatch.setattr(app_window, "EDGE_PATHS", ())

    command = app_window.browser_command("http://localhost:5173")

    assert command is not None
    assert str(chrome) == command[0]
    assert "--disable-features=WebRtcAllowInputVolumeAdjustment" in command
    assert "--app=http://localhost:5173" in command


def test_main_no_longer_references_missing_face_auth_runner():
    text = Path("main.py").read_text(encoding="utf-8")
    assert "face_auth_runner.py" not in text
    assert "_face_auth_subprocess" not in text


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


def test_windows_audio_ducking_status_is_read_only(monkeypatch) -> None:
    registry: dict[str, int] = {"UserDuckingPreference": 3}
    fake_winreg = _FakeWinReg(registry)

    monkeypatch.setattr(audio_ducking.os, "name", "nt", raising=False)
    monkeypatch.setitem(__import__("sys").modules, "winreg", fake_winreg)
    monkeypatch.delenv("FRIDAY_DISABLE_WINDOWS_AUDIO_DUCKING", raising=False)

    result = audio_ducking.get_windows_audio_ducking_status()

    assert result["success"] is True
    assert result["configured"] is True
    assert result["current"] == 3
    assert registry["UserDuckingPreference"] == 3


def test_browser_mic_capture_uses_non_ducking_constraints() -> None:
    app_js = Path("frontend/static/js/app.js").read_text(encoding="utf-8")

    assert "primeMicCapture: false" in app_js
    assert "enableEnergyBargeIn: false" in app_js
    assert "const NON_DUCKING_MIC_CONSTRAINTS" in app_js
    assert "echoCancellation: false" in app_js
    assert "noiseSuppression: false" in app_js
    assert "autoGainControl: false" in app_js
    assert "suppressLocalAudioPlayback: false" in app_js
    assert "echoCancellation: true" not in app_js
    assert "noiseSuppression: true" not in app_js
    assert "autoGainControl: true" not in app_js


def test_extra_browser_mic_streams_are_opt_in() -> None:
    app_js = Path("frontend/static/js/app.js").read_text(encoding="utf-8")

    assert "if (CONFIG.primeMicCapture)" in app_js
    assert "if (CONFIG.enableEnergyBargeIn)" in app_js
    assert "startInterruptSpeechMonitor();" in app_js


def test_frontend_voice_stays_awake_and_preserves_tts_queue() -> None:
    app_js = Path("frontend/static/js/app.js").read_text(encoding="utf-8")

    assert "state.listeningForCommand = true;" in app_js
    assert "Listening for next command" in app_js
    assert "Queued — will run after I finish speaking" in app_js
    assert "Executing queued command after TTS" in app_js
    assert "Discarding queued command — identified as TTS echo" in app_js


def test_frontend_voice_process_uses_selected_voice() -> None:
    app_js = Path("frontend/static/js/app.js").read_text(encoding="utf-8")

    assert "function getSelectedVoiceId()" in app_js
    assert "localStorage.getItem('friday_voice')" in app_js
    assert "voice: getSelectedVoiceId()" in app_js


def test_frontend_tts_interrupt_paths_are_present() -> None:
    app_js = Path("frontend/static/js/app.js").read_text(encoding="utf-8")

    assert ">>> TTS INTERRUPT (local) <<<" in app_js
    assert ">>> TTS INTERRUPT STEM DETECTED <<<" in app_js
    assert ">>> TTS INTERRUPT DETECTED (API) <<<" in app_js
    assert app_js.count("stopTtsPlayback();") >= 4


def test_configure_tesseract_cmd_from_env(monkeypatch):
    configured = r"F:\Program Files\tesseract\tesseract.exe"
    monkeypatch.setenv("TESSERACT_CMD", configured)
    monkeypatch.delenv("PYTESSERACT_TESSERACT_CMD", raising=False)
    monkeypatch.delenv("TESSERACT_PATH", raising=False)

    fake = _FakePytesseract()

    assert automation.resolve_tesseract_command() == configured
    assert automation._configure_tesseract_binary(fake) == configured
    assert fake.pytesseract.tesseract_cmd == configured


def test_configure_tesseract_cmd_from_install_dir(monkeypatch, tmp_path):
    install_dir = tmp_path / "tesseract"
    install_dir.mkdir()
    expected = str(install_dir / "tesseract.exe")

    monkeypatch.delenv("TESSERACT_CMD", raising=False)
    monkeypatch.delenv("PYTESSERACT_TESSERACT_CMD", raising=False)
    monkeypatch.setenv("TESSERACT_PATH", str(install_dir))

    fake = _FakePytesseract()

    assert automation.resolve_tesseract_command() == expected
    assert automation._configure_tesseract_binary(fake) == expected
    assert fake.pytesseract.tesseract_cmd == expected


def test_configure_tesseract_without_env_leaves_default(monkeypatch):
    monkeypatch.delenv("TESSERACT_CMD", raising=False)
    monkeypatch.delenv("PYTESSERACT_TESSERACT_CMD", raising=False)
    monkeypatch.delenv("TESSERACT_PATH", raising=False)

    fake = _FakePytesseract()

    assert automation.resolve_tesseract_command() is None
    assert automation._configure_tesseract_binary(fake) is None
    assert fake.pytesseract.tesseract_cmd == "tesseract"


def test_windows_volume_uses_endpoint_volume_wrapper(monkeypatch):
    volume = FakeVolume(0.37)
    speaker = EndpointVolumeSpeaker(volume)
    install_fake_pycaw(monkeypatch, speaker)

    assert not hasattr(speaker, "Activate")
    assert system.get_volume_level() == 37

    result = system.adjust_volume(82)
    assert result == {"success": True, "volume": 82, "message": "Volume set to 82%"}
    assert volume.scalar == 0.82

    result = system.mute_audio(False)
    assert result == {"success": True, "muted": False, "message": "Audio unmuted"}
    assert volume.muted == 0


def test_windows_volume_keeps_legacy_activate_path(monkeypatch):
    volume = FakeVolume()
    endpoint = LegacyEndpoint(volume)
    speaker = LegacySpeaker(endpoint)
    endpoint_interface = install_fake_pycaw(monkeypatch, speaker)

    result = system.adjust_volume(120)

    assert result == {"success": True, "volume": 100, "message": "Volume set to 100%"}
    assert volume.scalar == 1.0
    assert endpoint.queried_interface is endpoint_interface
    assert speaker.activate_args == ("fake-endpoint-volume-iid", 23, None)
