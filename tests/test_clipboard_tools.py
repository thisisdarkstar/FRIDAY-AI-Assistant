from backend.agent.friday_agent import FridayAgent


def test_legacy_clipboard_write_accepts_bool_result(monkeypatch):
    import backend.tools.clipboard as clipboard

    monkeypatch.setattr(clipboard, "write_clipboard", lambda text: True)

    agent = FridayAgent.__new__(FridayAgent)
    result = agent._handle_clipboard("write hello")

    assert result == "Copied to clipboard: hello"


def test_legacy_clipboard_write_reports_dict_error(monkeypatch):
    import backend.tools.clipboard as clipboard

    monkeypatch.setattr(
        clipboard,
        "write_clipboard",
        lambda text: {"success": False, "error": "clipboard unavailable"},
    )

    agent = FridayAgent.__new__(FridayAgent)
    result = agent._handle_clipboard("write hello")

    assert result == "Could not write to clipboard: clipboard unavailable"
