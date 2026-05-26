from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
import sys
import types

from backend.tools import automation, files, reminders, screenshot, system, window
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
    comtypes_module.CoInitialize = lambda: None
    comtypes_module.CoUninitialize = lambda: None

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

    command = app_window.browser_command("http://localhost:9999")

    assert command is not None
    assert str(chrome) == command[0]
    assert "--disable-features=WebRtcAllowInputVolumeAdjustment" in command
    assert "--app=http://localhost:9999" in command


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
    core_js = Path("frontend/static/js/app-core.js").read_text(encoding="utf-8")
    template = Path("frontend/templates/index.html").read_text(encoding="utf-8")

    assert "js/app-core.js" in template
    assert "primeMicCapture: false" in core_js
    assert "enableEnergyBargeIn: false" in core_js
    assert "const NON_DUCKING_MIC_CONSTRAINTS" in core_js
    assert "echoCancellation: false" in core_js
    assert "noiseSuppression: false" in core_js
    assert "autoGainControl: false" in core_js
    assert "suppressLocalAudioPlayback: false" in core_js
    assert "echoCancellation: true" not in core_js
    assert "noiseSuppression: true" not in core_js
    assert "autoGainControl: true" not in core_js


def test_extra_browser_mic_streams_are_opt_in() -> None:
    app_js = Path("frontend/static/js/app.js").read_text(encoding="utf-8")

    assert "if (CONFIG.primeMicCapture)" in app_js
    assert "if (CONFIG.enableEnergyBargeIn)" in app_js
    assert "startInterruptSpeechMonitor();" in app_js


def test_frontend_voice_stays_awake_and_preserves_tts_queue() -> None:
    app_js = Path("frontend/static/js/app.js").read_text(encoding="utf-8")
    transcript_js = Path("frontend/static/js/voice-transcript.js").read_text(encoding="utf-8")
    tts_js = Path("frontend/static/js/voice-tts.js").read_text(encoding="utf-8")

    assert "state.listeningForCommand = true;" in app_js
    assert "Listening for next command" in app_js
    assert "recognized.finalTranscript.length >= 2" in app_js
    assert "Queued - will run after I finish speaking" in transcript_js
    assert "Executing queued command after TTS" in tts_js
    assert "Discarding queued command - identified as TTS echo" in tts_js


def test_frontend_buffers_split_command_transcripts() -> None:
    core_js = Path("frontend/static/js/app-core.js").read_text(encoding="utf-8")
    transcript_js = Path("frontend/static/js/voice-transcript.js").read_text(encoding="utf-8")
    template = Path("frontend/templates/index.html").read_text(encoding="utf-8")

    assert "COMMAND_FINAL_FLUSH_MS" in core_js
    assert "js/voice-transcript.js" in template
    assert "collectRecognitionTranscript(event)" in transcript_js
    assert "event.resultIndex" in transcript_js
    assert "mergeTranscriptParts" in transcript_js
    assert "appendCommandFinalTranscript" in transcript_js
    assert "flushBufferedCommandTranscript" in transcript_js


def test_frontend_globe_animation_syncs_with_stt_and_tts_events() -> None:
    core_js = Path("frontend/static/js/app-core.js").read_text(encoding="utf-8")
    app_js = Path("frontend/static/js/app.js").read_text(encoding="utf-8")
    transcript_js = Path("frontend/static/js/voice-transcript.js").read_text(encoding="utf-8")
    visualizer_js = Path("frontend/static/js/voice-visualizer.js").read_text(encoding="utf-8")
    template = Path("frontend/templates/index.html").read_text(encoding="utf-8")

    # STT visual state still exists
    assert "voiceVisual" in core_js
    assert "noteSttVisualActivity" in transcript_js
    assert "getSttVisualActivity" in transcript_js
    assert "resetSttVisualActivity" in transcript_js
    assert "STT_VISUAL_DECAY_MS" in core_js
    assert "recognized.isFinal ? 'final' : 'interim'" in app_js
    assert "js/voice-visualizer.js" in template
    assert "const sttActivity = getSttVisualActivity();" in visualizer_js

    # Pulse now reacts to both TTS playback and actual STT activity
    assert (
        "const pulseActive = ttsActive || state.ttsState.bargeInActive || sttActivity > 0.16;"
        in visualizer_js
    )
    assert "const pulseInterval = ttsActive ? 560 : 760;" in visualizer_js
    assert "const pulseLife = ttsActive ? 1050 : 950;" in visualizer_js
    assert "pulseRings.push({" in visualizer_js
    assert "intensity: Math.max(0.45, sttActivity)" in visualizer_js

    # Pulse ring renders with the active globe/TTS color
    assert "ctx.strokeStyle = `rgba(${cr}, ${cg}, ${cb}, ${alpha})`;" in visualizer_js
    assert "const pulseRadius = r * (1.03 + age * 0.42);" in visualizer_js


def test_frontend_voice_process_uses_selected_voice() -> None:
    app_js = Path("frontend/static/js/app.js").read_text(encoding="utf-8")
    settings_js = Path("frontend/static/js/settings.js").read_text(encoding="utf-8")
    template = Path("frontend/templates/index.html").read_text(encoding="utf-8")

    assert "js/settings.js" in template
    assert "function getSelectedVoiceId()" in settings_js
    assert "localStorage.getItem('friday_voice')" in settings_js
    assert "voice: getSelectedVoiceId()" in app_js


def test_frontend_command_activity_is_loaded_as_split_script() -> None:
    app_js = Path("frontend/static/js/app.js").read_text(encoding="utf-8")
    activity_js = Path("frontend/static/js/activity.js").read_text(encoding="utf-8")
    template = Path("frontend/templates/index.html").read_text(encoding="utf-8")

    assert "js/activity.js" in template
    assert "applyResponseEnvelope(data)" in app_js
    assert "async function processCommand(text)" in activity_js
    assert "function applyResponseEnvelope(data)" in activity_js
    assert "function escapeHtml(text)" in activity_js


def test_frontend_system_status_is_loaded_as_split_script() -> None:
    bootstrap_js = Path("frontend/static/js/bootstrap.js").read_text(encoding="utf-8")
    system_js = Path("frontend/static/js/system-status.js").read_text(encoding="utf-8")
    template = Path("frontend/templates/index.html").read_text(encoding="utf-8")

    assert "js/system-status.js" in template
    assert "startSystemPolling();" in bootstrap_js
    assert "function startSystemPolling()" in system_js
    assert "async function setVolume" in system_js
    assert "async function setBrightness" in system_js


def test_frontend_ui_wiring_is_loaded_as_split_script() -> None:
    bootstrap_js = Path("frontend/static/js/bootstrap.js").read_text(encoding="utf-8")
    ui_js = Path("frontend/static/js/ui.js").read_text(encoding="utf-8")
    template = Path("frontend/templates/index.html").read_text(encoding="utf-8")

    assert "js/ui.js" in template
    assert "initEventListeners();" in bootstrap_js
    assert "function initEventListeners()" in ui_js
    assert "function initActivityTabs()" in ui_js
    assert "toggleFridayVoice();" in ui_js


def test_frontend_bootstrap_is_loaded_last_as_split_script() -> None:
    app_js = Path("frontend/static/js/app.js").read_text(encoding="utf-8")
    bootstrap_js = Path("frontend/static/js/bootstrap.js").read_text(encoding="utf-8")
    template = Path("frontend/templates/index.html").read_text(encoding="utf-8")

    assert "js/bootstrap.js" in template
    assert "document.addEventListener('DOMContentLoaded'" not in app_js
    assert "document.addEventListener('DOMContentLoaded'" in bootstrap_js
    assert "startSttWatchdog();" in bootstrap_js
    assert template.rfind("js/bootstrap.js") > template.rfind("js/screenshots.js")


def test_frontend_tts_interrupt_paths_are_present() -> None:
    app_js = Path("frontend/static/js/app.js").read_text(encoding="utf-8")
    transcript_js = Path("frontend/static/js/voice-transcript.js").read_text(encoding="utf-8")
    tts_js = Path("frontend/static/js/voice-tts.js").read_text(encoding="utf-8")
    combined_js = app_js + transcript_js + tts_js

    assert ">>> TTS INTERRUPT (local) <<<" in app_js
    assert ">>> TTS INTERRUPT STEM DETECTED <<<" in app_js
    assert ">>> TTS INTERRUPT DETECTED (API) <<<" in transcript_js
    assert "js/voice-tts.js" in Path("frontend/templates/index.html").read_text(encoding="utf-8")
    assert combined_js.count("stopTtsPlayback();") >= 4


def test_frontend_screenshot_gallery_escapes_names_and_uses_delegated_handlers() -> None:
    bootstrap_js = Path("frontend/static/js/bootstrap.js").read_text(encoding="utf-8")
    screenshots_js = Path("frontend/static/js/screenshots.js").read_text(encoding="utf-8")
    template = Path("frontend/templates/index.html").read_text(encoding="utf-8")

    assert "loadScreenshots();" in bootstrap_js
    assert "js/screenshots.js" in template
    assert "const safeName = escapeHtml(s.name || 'Screenshot');" in screenshots_js
    assert "data-screenshot-action=\"delete\"" in screenshots_js
    assert "function attachScreenshotActionHandlers(grid)" in screenshots_js
    assert "onclick=\"deleteScreenshot" not in screenshots_js
    assert "onclick=\"openScreenshot" not in screenshots_js


def test_frontend_diagnostics_are_loaded_as_split_script() -> None:
    bootstrap_js = Path("frontend/static/js/bootstrap.js").read_text(encoding="utf-8")
    diagnostics_js = Path("frontend/static/js/diagnostics.js").read_text(encoding="utf-8")
    template = Path("frontend/templates/index.html").read_text(encoding="utf-8")

    assert "loadHealthStatus();" in bootstrap_js
    assert "js/diagnostics.js" in template
    assert "async function loadHealthStatus()" in diagnostics_js
    assert "function renderDiagnosticsPanel(data)" in diagnostics_js
    assert "lastIgnoredText" in diagnostics_js
    assert "Schema Coverage" in diagnostics_js
    assert "Reminders" in diagnostics_js
    assert "Runtime" in diagnostics_js


def test_frontend_client_llm_is_optional_not_active_brain() -> None:
    template = Path("frontend/templates/index.html").read_text(encoding="utf-8")
    settings_js = Path("frontend/static/js/settings.js").read_text(encoding="utf-8")
    nano_js = Path("frontend/static/js/gemini-nano.js").read_text(encoding="utf-8")
    activity_js = Path("frontend/static/js/activity.js").read_text(encoding="utf-8")

    assert "clientLlmEnabled" in template
    assert 'name="brain"' not in template
    assert "CLIENT_LLM" not in template
    assert "client_llm_enabled" in settings_js
    assert "initialPrompts" in nano_js
    assert "systemPrompt" not in nano_js
    assert "data.client_llm" in activity_js
    assert "gemini_context" not in activity_js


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


def test_find_and_click_preview_does_not_click(monkeypatch):
    clicked = []
    fake_pyautogui = SimpleNamespace(
        screenshot=lambda: object(),
        size=lambda: (200, 200),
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

    result = automation.find_and_click("submit", preview=True)

    assert result["success"] is True
    assert result["preview"] is True
    assert result["x"] == 35
    assert result["y"] == 30
    assert result["confidence"] == 96.25
    assert clicked == []


def test_find_and_click_rejects_offscreen_target(monkeypatch):
    clicked = []
    fake_pyautogui = SimpleNamespace(
        screenshot=lambda: object(),
        size=lambda: (100, 100),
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
            "left": [500],
            "top": [20],
            "width": [50],
            "height": [20],
        }

    fake_pytesseract.image_to_data = fake_image_to_data
    monkeypatch.setitem(sys.modules, "pyautogui", fake_pyautogui)
    monkeypatch.setitem(sys.modules, "pytesseract", fake_pytesseract)

    result = automation.find_and_click("submit")

    assert result["success"] is False
    assert "outside the visible screen bounds" in result["error"]
    assert clicked == []


def test_mouse_scroll_preserves_preferred_default_step_count(monkeypatch):
    scroll_amounts = []
    fake_pyautogui = SimpleNamespace(scroll=lambda amount: scroll_amounts.append(amount))
    monkeypatch.setitem(sys.modules, "pyautogui", fake_pyautogui)

    result = automation.mouse_scroll()

    assert result["success"] is True
    assert result["direction"] == "down"
    assert result["clicks"] == 500
    assert scroll_amounts == [-500]


def test_mouse_scroll_clamps_large_direct_tool_requests(monkeypatch):
    scroll_amounts = []
    fake_pyautogui = SimpleNamespace(scroll=lambda amount: scroll_amounts.append(amount))
    monkeypatch.setitem(sys.modules, "pyautogui", fake_pyautogui)

    result = automation.mouse_scroll("up", 5000)

    assert result["success"] is True
    assert result["clicks"] == 1500
    assert result["requested_clicks"] == 5000
    assert result["clamped"] is True
    assert scroll_amounts == [1500]


def test_mouse_scroll_rejects_invalid_direction_without_scrolling(monkeypatch):
    scroll_amounts = []
    fake_pyautogui = SimpleNamespace(scroll=lambda amount: scroll_amounts.append(amount))
    monkeypatch.setitem(sys.modules, "pyautogui", fake_pyautogui)

    result = automation.mouse_scroll("sideways", 3)

    assert result["success"] is False
    assert "direction" in result["error"]
    assert scroll_amounts == []


def test_browser_page_shortcuts_use_expected_keys(monkeypatch):
    calls = []
    fake_pyautogui = SimpleNamespace(
        hotkey=lambda *keys: calls.append(("hotkey", keys)),
        write=lambda text: calls.append(("write", text)),
    )
    monkeypatch.setitem(sys.modules, "pyautogui", fake_pyautogui)

    assert window.focus_address_bar()["success"] is True
    assert window.browser_find_text("cats")["success"] is True
    assert window.browser_zoom("in")["success"] is True
    assert window.browser_zoom("out")["success"] is True
    assert window.browser_zoom("reset")["success"] is True

    assert calls == [
        ("hotkey", ("ctrl", "l")),
        ("hotkey", ("ctrl", "f")),
        ("write", "cats"),
        ("hotkey", ("ctrl", "=")),
        ("hotkey", ("ctrl", "-")),
        ("hotkey", ("ctrl", "0")),
    ]


def test_copy_current_url_copies_address_bar_and_reads_clipboard(monkeypatch):
    calls = []
    fake_pyautogui = SimpleNamespace(
        hotkey=lambda *keys: calls.append(("hotkey", keys)),
    )
    fake_pyperclip = SimpleNamespace(paste=lambda: "https://example.com/page")
    monkeypatch.setitem(sys.modules, "pyautogui", fake_pyautogui)
    monkeypatch.setitem(sys.modules, "pyperclip", fake_pyperclip)

    result = window.copy_current_url()

    assert result["success"] is True
    assert result["url"] == "https://example.com/page"
    assert calls == [
        ("hotkey", ("ctrl", "l")),
        ("hotkey", ("ctrl", "c")),
    ]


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


def test_preview_delete_file_reports_directory_contents(monkeypatch, tmp_path):
    safe_root = tmp_path / "safe"
    target = safe_root / "folder"
    target.mkdir(parents=True)
    (target / "note.txt").write_text("keep me", encoding="utf-8")
    (target / "image.png").write_text("fake", encoding="utf-8")
    monkeypatch.setattr(files, "_safe_roots", lambda: [safe_root.resolve()])
    monkeypatch.setattr(files, "_BLOCKED_SEGMENTS", ())

    result = files.preview_delete_file(str(target))

    assert result["success"] is True
    assert result["is_dir"] is True
    assert result["child_count"] == 2
    assert result["total_entries"] == 2
    assert "note.txt" in result["sample_children"]
    assert target.exists()


def test_open_screenshot_index_resolves_newest_first(monkeypatch, tmp_path):
    shots = tmp_path / "screenshots"
    shots.mkdir()
    (shots / "screenshot_20260101_010000.png").write_bytes(b"old")
    (shots / "screenshot_20260102_010000.png").write_bytes(b"new")
    opened: list[str] = []

    monkeypatch.setattr(screenshot, "SCREENSHOT_DIR", str(shots))
    monkeypatch.setattr(screenshot.os, "startfile", lambda path: opened.append(path), raising=False)

    result = screenshot.open_screenshot_index(1)

    assert result["success"] is True
    assert result["path"].endswith("screenshot_20260102_010000.png")
    assert opened == [result["path"]]


def test_delete_screenshot_index_resolves_newest_first(monkeypatch, tmp_path):
    shots = tmp_path / "screenshots"
    shots.mkdir()
    old = shots / "screenshot_20260101_010000.png"
    new = shots / "screenshot_20260102_010000.png"
    old.write_bytes(b"old")
    new.write_bytes(b"new")

    monkeypatch.setattr(screenshot, "SCREENSHOT_DIR", str(shots))

    result = screenshot.delete_screenshot_index(1)

    assert result["success"] is True
    assert result["deleted"] == "screenshot_20260102_010000.png"
    assert old.exists()
    assert not new.exists()


def test_describe_screen_uses_local_ocr(monkeypatch):
    class FakeImage:
        width = 800
        height = 600
        size = (800, 600)

    fake_image_grab = SimpleNamespace(grab=lambda bbox=None: FakeImage())
    fake_pytesseract = SimpleNamespace(
        pytesseract=SimpleNamespace(tesseract_cmd="tesseract"),
        image_to_string=lambda image: "Hello Friday\nSubmit",
    )

    monkeypatch.setattr("PIL.ImageGrab.grab", fake_image_grab.grab)
    monkeypatch.setitem(sys.modules, "pytesseract", fake_pytesseract)

    result = screenshot.describe_screen()

    assert result["success"] is True
    assert result["width"] == 800
    assert result["height"] == 600
    assert result["text"] == "Hello Friday\nSubmit"
    assert "Visible text: Hello Friday Submit" in result["message"]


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


def test_reschedule_reminder_updates_store_and_rearms_timer(monkeypatch, tmp_path):
    data_file = tmp_path / "reminders.json"
    old_timer = FakeTimer()
    created_timers = []

    class CapturingTimer(FakeTimer):
        def __init__(self, delay, callback, args=()):
            super().__init__()
            self.delay = delay
            self.callback = callback
            self.args = args
            created_timers.append(self)

        def start(self):
            self.started = True

    monkeypatch.setattr(reminders, "_DATA_FILE", data_file)
    monkeypatch.setattr(reminders.threading, "Timer", CapturingTimer)
    reminders._active_timers.clear()
    reminders._active_timers["pending1"] = old_timer
    reminders._save([
        {"id": "pending1", "message": "stretch", "fire_at": "2099-01-01T09:00:00", "fired": False},
    ])

    new_time = reminders.datetime.now() + reminders.timedelta(minutes=15)
    updated = reminders.reschedule_reminder("pending1", new_time)

    assert updated is not None
    assert updated["fire_at"] == new_time.isoformat()
    assert old_timer.cancelled is True
    assert created_timers[-1].started is True
    assert reminders._active_timers["pending1"] is created_timers[-1]
    assert reminders._load()[0]["fire_at"] == new_time.isoformat()
    reminders._active_timers.clear()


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


def test_gemini_nano_js_availability_check_handles_all_api_shapes() -> None:
    nano_js = Path("frontend/static/js/gemini-nano.js").read_text(encoding="utf-8")

    # Must support both the stable (window.LanguageModel) and legacy (window.ai) APIs
    assert "window.LanguageModel" in nano_js
    assert "window.ai && window.ai.languageModel" in nano_js
    assert "window.ai.canCreateTextSession" in nano_js

    # Availability check must cover all three status strings
    assert "'readily'" in nano_js
    assert "'available'" in nano_js
    assert "'downloadable'" in nano_js or "'downloading'" in nano_js

    # Session creation must handle both stable and legacy paths
    assert "lm.create(opts)" in nano_js
    assert "window.ai.createTextSession()" in nano_js


def test_gemini_nano_js_streaming_handles_cumulative_chunks() -> None:
    nano_js = Path("frontend/static/js/gemini-nano.js").read_text(encoding="utf-8")

    # Must detect and strip cumulative prefix from streaming chunks
    assert "chunk.startsWith(currentText)" in nano_js
    assert "chunk.substring(currentText.length)" in nano_js
    assert "fullText +=" in nano_js

    # Non-streaming fallback must exist
    assert "session.prompt(promptText)" in nano_js
    assert "session.promptStreaming" in nano_js


def test_gemini_nano_js_resets_session_on_error() -> None:
    nano_js = Path("frontend/static/js/gemini-nano.js").read_text(encoding="utf-8")

    # Session must be reset on error so the next call creates a fresh one
    assert "_geminiSession = null;" in nano_js
    assert "_geminiSessionSystemText = null;" in nano_js
    assert "onError(" in nano_js


def test_settings_js_wraps_gemini_check_in_try_catch() -> None:
    settings_js = Path("frontend/static/js/settings.js").read_text(encoding="utf-8")

    # refreshGeminiNanoStatus must have try/catch around the async availability call
    assert "try {" in settings_js
    assert "await checkGeminiNanoAvailability()" in settings_js
    assert "} catch (err) {" in settings_js


def test_settings_js_loadmodels_has_abort_controller_timeout() -> None:
    settings_js = Path("frontend/static/js/settings.js").read_text(encoding="utf-8")

    # loadModels must use AbortController so a slow LM Studio doesn't hang forever
    assert "AbortController" in settings_js
    assert "controller.abort()" in settings_js
    assert "signal: controller.signal" in settings_js
    assert "clearTimeout(timeoutId)" in settings_js


def test_settings_js_validates_inputs_before_post() -> None:
    settings_js = Path("frontend/static/js/settings.js").read_text(encoding="utf-8")

    # saveSettings must validate numeric ranges before POSTing
    assert "isNaN(tempVal)" in settings_js
    assert "isNaN(maxTokVal)" in settings_js
    assert "isNaN(timeoutVal)" in settings_js
    assert "http:// or https://" in settings_js
