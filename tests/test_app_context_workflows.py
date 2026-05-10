"""
App-context workflow tests.

Verifies that resolve_app_command() and dispatch_app_context_command() map
voice commands to the right hotkeys for each app tag, and that generic /
unknown apps fall through without errors.
"""

from __future__ import annotations

import unittest
from unittest import mock


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_app_info(exe_stem: str, app_tag: str, window_title: str = "Test Window"):
    return {
        "success": True,
        "app_name": exe_stem,
        "exe_name": exe_stem + ".exe",
        "exe_path": f"C:\\Program Files\\{exe_stem}.exe",
        "window_title": window_title,
        "pid": 1234,
        "app_tag": app_tag,
    }


class AppContextResolutionTests(unittest.TestCase):
    """Tests for resolve_app_command() - no filesystem or GUI access needed."""

    def _resolve(self, user_input: str, app_tag: str, exe: str = "chrome"):
        from backend.agent.workflows.app_context import resolve_app_command
        app_info = _make_app_info(exe, app_tag)
        return resolve_app_command(user_input, app_info=app_info)

    # ---- Browser commands ----

    def test_browser_next_tab(self):
        result = self._resolve("next tab", "browser")
        self.assertIsNotNone(result)
        self.assertEqual(result["hotkey"], ["ctrl", "tab"])

    def test_browser_previous_tab(self):
        result = self._resolve("previous tab", "browser")
        self.assertIsNotNone(result)
        self.assertEqual(result["hotkey"], ["ctrl", "shift", "tab"])

    def test_browser_new_tab(self):
        result = self._resolve("new tab", "browser")
        self.assertIsNotNone(result)
        self.assertEqual(result["hotkey"], ["ctrl", "t"])

    def test_browser_close_tab(self):
        result = self._resolve("close tab", "browser")
        self.assertIsNotNone(result)
        self.assertEqual(result["hotkey"], ["ctrl", "w"])

    def test_browser_find_on_page(self):
        result = self._resolve("find on page", "browser")
        self.assertIsNotNone(result)
        self.assertEqual(result["hotkey"], ["ctrl", "f"])

    def test_browser_zoom_in(self):
        result = self._resolve("zoom in", "browser")
        self.assertIsNotNone(result)
        self.assertEqual(result["hotkey"], ["ctrl", "="])

    def test_browser_zoom_out(self):
        result = self._resolve("zoom out", "browser")
        self.assertIsNotNone(result)
        self.assertEqual(result["hotkey"], ["ctrl", "-"])

    def test_browser_refresh(self):
        result = self._resolve("refresh", "browser")
        self.assertIsNotNone(result)
        self.assertEqual(result["hotkey"], ["ctrl", "r"])

    def test_browser_focus_address_bar(self):
        result = self._resolve("focus address bar", "browser")
        self.assertIsNotNone(result)
        self.assertEqual(result["hotkey"], ["ctrl", "l"])

    def test_browser_close_tab_alias(self):
        result = self._resolve("close the tab", "browser")
        self.assertIsNotNone(result)
        self.assertEqual(result["hotkey"], ["ctrl", "w"])

    # ---- VS Code commands ----

    def test_vscode_go_to_file(self):
        result = self._resolve("go to file", "vscode", exe="code")
        self.assertIsNotNone(result)
        self.assertEqual(result["hotkey"], ["ctrl", "p"])

    def test_vscode_toggle_terminal(self):
        result = self._resolve("toggle terminal", "vscode", exe="code")
        self.assertIsNotNone(result)
        self.assertEqual(result["hotkey"], ["ctrl", "`"])

    def test_vscode_format_document(self):
        result = self._resolve("format document", "vscode", exe="code")
        self.assertIsNotNone(result)
        self.assertEqual(result["hotkey"], ["shift", "alt", "f"])

    def test_vscode_run(self):
        result = self._resolve("run", "vscode", exe="code")
        self.assertIsNotNone(result)
        self.assertEqual(result["hotkey"], ["f5"])

    def test_vscode_find(self):
        result = self._resolve("find", "vscode", exe="code")
        self.assertIsNotNone(result)
        self.assertEqual(result["hotkey"], ["ctrl", "f"])

    def test_vscode_command_palette(self):
        result = self._resolve("command palette", "vscode", exe="code")
        self.assertIsNotNone(result)
        self.assertEqual(result["hotkey"], ["ctrl", "shift", "p"])

    # ---- Explorer commands ----

    def test_explorer_new_folder(self):
        result = self._resolve("new folder", "explorer", exe="explorer")
        self.assertIsNotNone(result)
        self.assertEqual(result["hotkey"], ["ctrl", "shift", "n"])

    def test_explorer_rename(self):
        result = self._resolve("rename", "explorer", exe="explorer")
        self.assertIsNotNone(result)
        self.assertEqual(result["hotkey"], ["f2"])

    def test_explorer_address_bar(self):
        result = self._resolve("address bar", "explorer", exe="explorer")
        self.assertIsNotNone(result)
        self.assertEqual(result["hotkey"], ["alt", "d"])

    # ---- Media commands ----

    def test_media_fullscreen(self):
        result = self._resolve("fullscreen", "media", exe="vlc")
        self.assertIsNotNone(result)
        self.assertEqual(result["hotkey"], ["f"])

    def test_media_play_pause(self):
        result = self._resolve("play pause", "media", exe="vlc")
        self.assertIsNotNone(result)
        self.assertEqual(result["hotkey"], ["space"])

    def test_media_mute(self):
        result = self._resolve("mute", "media", exe="vlc")
        self.assertIsNotNone(result)
        self.assertEqual(result["hotkey"], ["m"])

    # ---- Terminal commands ----

    def test_terminal_new_tab(self):
        result = self._resolve("new tab", "terminal", exe="windowsterminal")
        self.assertIsNotNone(result)
        self.assertEqual(result["hotkey"], ["ctrl", "shift", "t"])

    def test_terminal_clear(self):
        result = self._resolve("clear", "terminal", exe="windowsterminal")
        self.assertIsNotNone(result)
        self.assertEqual(result["hotkey"], ["ctrl", "l"])

    # ---- No match / generic app ----

    def test_generic_app_returns_none(self):
        from backend.agent.workflows.app_context import resolve_app_command
        app_info = _make_app_info("notepad", "generic")
        result = resolve_app_command("next tab", app_info=app_info)
        self.assertIsNone(result)

    def test_unknown_command_for_browser_returns_none(self):
        result = self._resolve("make me a sandwich", "browser")
        self.assertIsNone(result)

    def test_failed_app_info_returns_none(self):
        from backend.agent.workflows.app_context import resolve_app_command
        result = resolve_app_command("next tab", app_info={"success": False})
        self.assertIsNone(result)

    def test_none_app_info_calls_get_foreground(self):
        from backend.agent.workflows.app_context import resolve_app_command
        with mock.patch(
            "backend.agent.workflows.app_context.resolve_app_command.__wrapped__"
            if hasattr(resolve_app_command, "__wrapped__") else
            "backend.tools.system.get_foreground_app_info",
            return_value={"success": False},
        ):
            # When get_foreground_app_info fails, result should be None (no crash)
            result = resolve_app_command("next tab", app_info=None)
            self.assertIsNone(result)

    # ---- Alias resolution ----

    def test_switch_tab_alias_maps_to_next_tab(self):
        result = self._resolve("switch tab", "browser")
        self.assertIsNotNone(result)
        self.assertEqual(result["hotkey"], ["ctrl", "tab"])

    def test_prev_tab_alias_maps_to_previous_tab(self):
        result = self._resolve("prev tab", "browser")
        self.assertIsNotNone(result)
        self.assertEqual(result["hotkey"], ["ctrl", "shift", "tab"])

    def test_find_in_page_alias_maps_to_find_on_page(self):
        result = self._resolve("find in page", "browser")
        self.assertIsNotNone(result)
        self.assertEqual(result["hotkey"], ["ctrl", "f"])

    # ---- Prefix match ----

    def test_prefix_match_zoom_in_extra_word(self):
        result = self._resolve("zoom in a bit", "browser")
        self.assertIsNotNone(result)
        self.assertEqual(result["hotkey"], ["ctrl", "="])


class AppContextDispatchTests(unittest.TestCase):
    """Tests for dispatch_app_context_command() - mocks pyautogui."""

    @mock.patch("backend.tools.automation.press_hotkey")
    def test_dispatch_hotkey_called(self, mock_hotkey):
        mock_hotkey.return_value = {"success": True, "action": "hotkey"}
        from backend.agent.workflows.app_context import dispatch_app_context_command

        result = dispatch_app_context_command({
            "app_tag": "browser",
            "app_name": "chrome",
            "window_title": "Google Chrome",
            "command": "next tab",
            "hotkey": ["ctrl", "tab"],
        })
        mock_hotkey.assert_called_once_with("ctrl", "tab")
        self.assertIn("next tab", result.lower())

    @mock.patch("backend.tools.automation.press_hotkey")
    def test_dispatch_single_key_via_hotkey(self, mock_hotkey):
        mock_hotkey.return_value = {"success": True, "action": "hotkey"}
        from backend.agent.workflows.app_context import dispatch_app_context_command

        result = dispatch_app_context_command({
            "app_tag": "media",
            "app_name": "vlc",
            "window_title": "VLC",
            "command": "fullscreen",
            "hotkey": ["f"],
        })
        mock_hotkey.assert_called_once_with("f")
        self.assertIn("fullscreen", result.lower())

    @mock.patch("backend.tools.automation.press_hotkey")
    def test_dispatch_returns_error_message_on_failure(self, mock_hotkey):
        mock_hotkey.return_value = {"success": False, "error": "pyautogui not installed"}
        from backend.agent.workflows.app_context import dispatch_app_context_command

        result = dispatch_app_context_command({
            "app_tag": "browser",
            "app_name": "chrome",
            "window_title": "Google Chrome",
            "command": "next tab",
            "hotkey": ["ctrl", "tab"],
        })
        self.assertIn("next tab", result.lower())
        self.assertIn("could not", result.lower())


class GetForegroundAppInfoTests(unittest.TestCase):
    """Tests for get_foreground_app_info() - mocks win32gui/psutil."""

    @mock.patch("win32gui.GetForegroundWindow", return_value=12345)
    @mock.patch("win32gui.GetWindowText", return_value="Google Chrome")
    @mock.patch("win32process.GetWindowThreadProcessId", return_value=(100, 5678))
    @mock.patch("psutil.Process")
    def test_returns_browser_tag_for_chrome(
        self, mock_proc_cls, mock_pid, mock_title, mock_hwnd
    ):
        mock_proc = mock.Mock()
        mock_proc.name.return_value = "chrome.exe"
        mock_proc.exe.return_value = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
        mock_proc_cls.return_value = mock_proc

        from backend.tools.system import get_foreground_app_info
        result = get_foreground_app_info()

        self.assertTrue(result["success"])
        self.assertEqual(result["app_tag"], "browser")
        self.assertEqual(result["app_name"], "chrome")
        self.assertEqual(result["window_title"], "Google Chrome")

    @mock.patch("win32gui.GetForegroundWindow", return_value=12345)
    @mock.patch("win32gui.GetWindowText", return_value="Visual Studio Code")
    @mock.patch("win32process.GetWindowThreadProcessId", return_value=(100, 9999))
    @mock.patch("psutil.Process")
    def test_returns_vscode_tag_for_code_exe(
        self, mock_proc_cls, mock_pid, mock_title, mock_hwnd
    ):
        mock_proc = mock.Mock()
        mock_proc.name.return_value = "Code.exe"
        mock_proc.exe.return_value = r"C:\Users\demo\AppData\Local\Programs\Microsoft VS Code\Code.exe"
        mock_proc_cls.return_value = mock_proc

        from backend.tools.system import get_foreground_app_info
        result = get_foreground_app_info()

        self.assertTrue(result["success"])
        self.assertEqual(result["app_tag"], "vscode")

    @mock.patch("win32gui.GetForegroundWindow", return_value=12345)
    @mock.patch("win32gui.GetWindowText", return_value="Notepad")
    @mock.patch("win32process.GetWindowThreadProcessId", return_value=(100, 1111))
    @mock.patch("psutil.Process")
    def test_unknown_app_returns_generic_tag(
        self, mock_proc_cls, mock_pid, mock_title, mock_hwnd
    ):
        mock_proc = mock.Mock()
        mock_proc.name.return_value = "SomeUnknownApp.exe"
        mock_proc.exe.return_value = r"C:\SomeApp\app.exe"
        mock_proc_cls.return_value = mock_proc

        from backend.tools.system import get_foreground_app_info
        result = get_foreground_app_info()

        self.assertTrue(result["success"])
        self.assertEqual(result["app_tag"], "generic")

    @mock.patch("win32gui.GetForegroundWindow", return_value=0)
    def test_no_foreground_window_returns_error(self, _):
        from backend.tools.system import get_foreground_app_info
        result = get_foreground_app_info()
        self.assertFalse(result["success"])


if __name__ == "__main__":
    unittest.main()
