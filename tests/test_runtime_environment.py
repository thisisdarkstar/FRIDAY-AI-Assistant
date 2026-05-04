from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
import sys
import types

from backend.tools import automation, files, reminders, system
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


class FakeTimer:
    def __init__(self) -> None:
        self.cancelled = False

    def cancel(self) -> None:
        self.cancelled = True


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


def test_frontend_buffers_split_command_transcripts() -> None:
    app_js = Path("frontend/static/js/app.js").read_text(encoding="utf-8")

    assert "COMMAND_FINAL_FLUSH_MS" in app_js
    assert "collectRecognitionTranscript(event)" in app_js
    assert "event.resultIndex" in app_js
    assert "mergeTranscriptParts" in app_js
    assert "appendCommandFinalTranscript" in app_js
    assert "flushBufferedCommandTranscript" in app_js


def test_frontend_globe_animation_syncs_with_stt_and_tts_events() -> None:
    app_js = Path("frontend/static/js/app.js").read_text(encoding="utf-8")

    # STT visual state still exists
    assert "voiceVisual" in app_js
    assert "noteSttVisualActivity" in app_js
    assert "getSttVisualActivity" in app_js
    assert "resetSttVisualActivity" in app_js
    assert "STT_VISUAL_DECAY_MS" in app_js
    assert "recognized.isFinal ? 'final' : 'interim'" in app_js
    assert "const sttActivity = getSttVisualActivity();" in app_js

    # Pulse now reacts to both TTS playback and actual STT activity
    assert (
        "const pulseActive = ttsActive || state.ttsState.bargeInActive || sttActivity > 0.16;"
        in app_js
    )
    assert "const pulseInterval = ttsActive ? 560 : 760;" in app_js
    assert "const pulseLife = ttsActive ? 1050 : 950;" in app_js
    assert "pulseRings.push({" in app_js
    assert "intensity: Math.max(0.45, sttActivity)" in app_js

    # Pulse ring renders with the active globe/TTS color
    assert "ctx.strokeStyle = `rgba(${cr}, ${cg}, ${cb}, ${alpha})`;" in app_js
    assert "const pulseRadius = r * (1.03 + age * 0.42);" in app_js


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


def test_frontend_screenshot_gallery_escapes_names_and_uses_delegated_handlers() -> None:
    app_js = Path("frontend/static/js/app.js").read_text(encoding="utf-8")

    assert "const safeName = escapeHtml(s.name || 'Screenshot');" in app_js
    assert "data-screenshot-action=\"delete\"" in app_js
    assert "function attachScreenshotActionHandlers(grid)" in app_js
    assert "onclick=\"deleteScreenshot" not in app_js
    assert "onclick=\"openScreenshot" not in app_js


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


def test_find_and_click_rejects_blank_target_without_screen_capture():
    result = automation.find_and_click("   ")

    assert result["success"] is False
    assert result["error"] == "No screen text target provided"


def test_find_and_click_accepts_decimal_ocr_confidence(monkeypatch):
    clicked = []
    fake_pyautogui = SimpleNamespace(
        screenshot=lambda: object(),
        click=lambda x, y: clicked.append((x, y)),
    )
    fake_pytesseract = SimpleNamespace(
        Output=SimpleNamespace(DICT="dict"),
        pytesseract=SimpleNamespace(tesseract_cmd="tesseract"),
    )

    def fake_image_to_data(_image, output_type):
        assert output_type == "dict"
        return {
            "text": ["Submit"],
            "conf": ["96.25"],
            "left": [10],
            "top": [20],
            "width": [50],
            "height": [20],
        }

    fake_pytesseract.image_to_data = fake_image_to_data
    monkeypatch.setitem(sys.modules, "pyautogui", fake_pyautogui)
    monkeypatch.setitem(sys.modules, "pytesseract", fake_pytesseract)

    result = automation.find_and_click("submit")

    assert result["success"] is True
    assert clicked == [(35, 30)]


def test_delete_file_refuses_directory_without_recursive(monkeypatch, tmp_path):
    safe_root = tmp_path / "safe"
    target = safe_root / "folder"
    target.mkdir(parents=True)
    (target / "note.txt").write_text("keep me", encoding="utf-8")
    monkeypatch.setattr(files, "_safe_roots", lambda: [safe_root.resolve()])
    monkeypatch.setattr(files, "_BLOCKED_SEGMENTS", ())

    result = files.delete_file(str(target))

    assert result["success"] is False
    assert result["requires_recursive"] is True
    assert "recursive=true" in result["error"]
    assert target.exists()
    assert (target / "note.txt").exists()


def test_delete_file_allows_directory_with_recursive_flag(monkeypatch, tmp_path):
    safe_root = tmp_path / "safe"
    target = safe_root / "folder"
    target.mkdir(parents=True)
    (target / "note.txt").write_text("delete me", encoding="utf-8")
    monkeypatch.setattr(files, "_safe_roots", lambda: [safe_root.resolve()])
    monkeypatch.setattr(files, "_BLOCKED_SEGMENTS", ())

    result = files.delete_file(str(target), recursive=True)

    assert result["success"] is True
    assert result["is_dir"] is True
    assert result["deleted_entries"] == 1
    assert not target.exists()


def test_dispatcher_requires_recursive_keyword_for_directory_delete(
    monkeypatch, tmp_path
):
    from backend.agent.friday_agent import FridayAgent

    safe_root = tmp_path / "safe"
    blocked_dir = safe_root / "blocked"
    recursive_dir = safe_root / "recursive"
    blocked_dir.mkdir(parents=True)
    recursive_dir.mkdir()
    (blocked_dir / "keep.txt").write_text("keep", encoding="utf-8")
    (recursive_dir / "delete.txt").write_text("delete", encoding="utf-8")
    monkeypatch.setattr(files, "_safe_roots", lambda: [safe_root.resolve()])
    monkeypatch.setattr(files, "_BLOCKED_SEGMENTS", ())

    dispatcher = FridayAgent().dispatcher
    blocked = dispatcher.dispatch(
        f"files delete_file {blocked_dir.as_posix()}", confirmed=True
    )
    deleted = dispatcher.dispatch(
        f'files delete_file file_path="{recursive_dir.as_posix()}" recursive=true',
        confirmed=True,
    )

    assert blocked is not None
    assert blocked.startswith("Could not delete that file:")
    assert "recursive=true" in blocked
    assert blocked_dir.exists()
    assert deleted is not None
    assert not deleted.startswith("Could not")
    assert not recursive_dir.exists()


def test_cancel_all_reminders_removes_pending_and_keeps_fired(monkeypatch, tmp_path):
    data_file = tmp_path / "reminders.json"
    pending_timer = FakeTimer()
    fired_timer = FakeTimer()

    monkeypatch.setattr(reminders, "_DATA_FILE", data_file)
    reminders._active_timers.clear()
    reminders._active_timers.update({
        "pending1": pending_timer,
        "fired1": fired_timer,
    })
    reminders._save([
        {"id": "pending1", "message": "pending", "fire_at": "2099-01-01T09:00:00", "fired": False},
        {"id": "fired1", "message": "done", "fire_at": "2000-01-01T09:00:00", "fired": True},
    ])

    removed = reminders.cancel_all_reminders()

    assert removed == 1
    assert pending_timer.cancelled is True
    assert fired_timer.cancelled is False
    assert reminders._load() == [
        {"id": "fired1", "message": "done", "fire_at": "2000-01-01T09:00:00", "fired": True},
    ]
    reminders._active_timers.clear()


def test_cancel_all_reminders_can_remove_fired_history_too(monkeypatch, tmp_path):
    data_file = tmp_path / "reminders.json"
    fired_timer = FakeTimer()

    monkeypatch.setattr(reminders, "_DATA_FILE", data_file)
    reminders._active_timers.clear()
    reminders._active_timers["fired1"] = fired_timer
    reminders._save([
        {"id": "fired1", "message": "done", "fire_at": "2000-01-01T09:00:00", "fired": True},
    ])

    removed = reminders.cancel_all_reminders(include_fired=True)

    assert removed == 1
    assert fired_timer.cancelled is True
    assert reminders._load() == []
    assert reminders._active_timers == {}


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
