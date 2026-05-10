from __future__ import annotations

from backend.agent.friday_agent import FridayAgent
from backend.core.session_memory import get_session_memory
from backend.tools.registry import (
    DeleteFileArgs,
    LevelArgs,
    MouseScrollArgs,
    ScreenDescriptionArgs,
    ScreenshotIndexArgs,
    Tool,
)


def test_dispatcher_keeps_full_search_query_and_results(monkeypatch) -> None:
    agent = FridayAgent()
    mem = get_session_memory()
    mem.clear_search()

    search_tool = agent.dispatcher.registry.get("search")
    assert search_tool is not None

    monkeypatch.setattr(
        search_tool,
        "function",
        lambda query, **kwargs: {
            "success": True,
            "query": query,
            "results": [{"title": "Python decorators", "url": "https://example.com/decorators"}],
            "message": "Found 1 result",
        },
    )

    agent.dispatcher.dispatch("search search python decorators tutorial")

    assert mem.last_search_query == "python decorators tutorial"
    assert mem.last_search_results[0]["url"] == "https://example.com/decorators"


def test_dispatcher_keeps_download_candidates_for_followups(monkeypatch) -> None:
    agent = FridayAgent()
    mem = get_session_memory()
    mem.last_download_candidates = []
    mem.last_download_query = None

    download_tool = agent.dispatcher.registry.get("download_from_query")
    assert download_tool is not None

    monkeypatch.setattr(
        download_tool,
        "function",
        lambda query, **kwargs: {
            "success": True,
            "query": query,
            "candidates": [
                {
                    "index": 1,
                    "title": "Python cheatsheet PDF",
                    "url": "https://example.com/python-cheatsheet.pdf",
                    "file_ext": "pdf",
                }
            ],
            "message": "Found 1 candidate",
        },
    )

    agent.dispatcher.dispatch("download download_from_query python cheatsheet pdf")

    assert mem.last_download_query == "python cheatsheet pdf"
    assert mem.last_download_candidates[0]["file_ext"] == "pdf"


def test_tool_execute_supports_varargs_payload() -> None:
    seen: list[tuple[str, ...]] = []

    def fake_hotkey(*keys):
        seen.append(tuple(keys))
        return {"success": True, "keys": list(keys)}

    tool = Tool(
        name="press_hotkey",
        description="Press hotkey",
        function=fake_hotkey,
        parameters={"keys": {"type": "array", "required": True}},
        category="automation",
    )

    result = tool.execute(keys=["ctrl", "shift", "esc"])

    assert result.success is True
    assert seen == [("ctrl", "shift", "esc")]


def test_tool_execute_preserves_confirmation_flags_from_dict_result() -> None:
    tool = Tool(
        name="dangerous_custom",
        description="Dangerous custom action",
        function=lambda target: {
            "success": True,
            "message": "Ready.",
            "requires_confirmation": True,
        },
        parameters={"target": {"type": "string", "required": True}},
        category="files",
    )

    result = tool.execute(target="note.txt")

    assert result.success is True
    assert result.needs_confirmation is True


def test_dispatcher_honors_tool_requested_confirmation() -> None:
    agent = FridayAgent()
    tool = Tool(
        name="dangerous_custom",
        description="Dangerous custom action",
        function=lambda target: {
            "success": True,
            "message": "Ready.",
            "needs_confirmation": True,
        },
        parameters={"target": {"type": "string", "required": True}},
        category="files",
    )

    result = agent.dispatcher._execute_tool(tool, "note.txt")

    assert result == "CONFIRMATION_REQUIRED:dangerous_custom:note.txt"


def test_registry_exposes_tool_schemas() -> None:
    agent = FridayAgent()

    schemas = agent.dispatcher.registry.schemas()

    assert schemas
    for schema in schemas:
        assert {"name", "description", "category", "parameters", "requires_confirmation", "retryable"} <= set(schema)
        assert isinstance(schema["parameters"], dict)

    categories = set(agent.dispatcher.registry.list_categories())
    schema_categories = {schema["category"] for schema in schemas}
    assert schema_categories <= categories


def test_all_registered_tools_have_explicit_arg_schemas() -> None:
    agent = FridayAgent()

    missing = [tool.name for tool in agent.dispatcher.registry.get_all_tools() if tool.arg_schema is None]

    assert missing == []


def test_registry_exposes_pydantic_schema_for_high_risk_tools() -> None:
    agent = FridayAgent()
    delete_tool = agent.dispatcher.registry.get("delete_file")
    assert delete_tool is not None

    schema = delete_tool.schema()

    assert delete_tool.arg_schema is DeleteFileArgs
    assert schema["arg_schema"] == "DeleteFileArgs"
    assert schema["json_schema"]["properties"]["file_path"]["minLength"] == 1
    assert schema["parameters"]["recursive"]["type"] == "boolean"


def test_registry_exposes_scroll_bounds_schema() -> None:
    agent = FridayAgent()
    scroll_tool = agent.dispatcher.registry.get("mouse_scroll")
    assert scroll_tool is not None

    schema = scroll_tool.schema()

    assert scroll_tool.arg_schema is MouseScrollArgs
    assert schema["parameters"]["clicks"]["default"] == 500
    assert schema["json_schema"]["properties"]["clicks"]["maximum"] == 1500


def test_registry_exposes_system_level_schema() -> None:
    agent = FridayAgent()
    volume_tool = agent.dispatcher.registry.get("adjust_volume")
    assert volume_tool is not None

    schema = volume_tool.schema()

    assert volume_tool.arg_schema is LevelArgs
    assert schema["json_schema"]["properties"]["level"]["minimum"] == 0
    assert schema["json_schema"]["properties"]["level"]["maximum"] == 100


def test_registry_exposes_screenshot_index_schema() -> None:
    agent = FridayAgent()
    open_tool = agent.dispatcher.registry.get("open_screenshot_index")
    delete_tool = agent.dispatcher.registry.get("delete_screenshot_index")

    assert open_tool is not None
    assert delete_tool is not None
    assert open_tool.arg_schema is ScreenshotIndexArgs
    assert delete_tool.arg_schema is ScreenshotIndexArgs
    assert delete_tool.requires_confirmation is True


def test_registry_exposes_screen_description_schema() -> None:
    agent = FridayAgent()
    tool = agent.dispatcher.registry.get("describe_screen")

    assert tool is not None
    assert tool.arg_schema is ScreenDescriptionArgs
    schema = tool.schema()["json_schema"]["properties"]
    assert {"x", "y", "width", "height"} <= set(schema)


def test_dispatch_result_preserves_structured_tool_payload(monkeypatch) -> None:
    agent = FridayAgent()
    screenshot_tool = agent.dispatcher.registry.get("delete_all_screenshots")
    assert screenshot_tool is not None

    monkeypatch.setattr(
        screenshot_tool,
        "function",
        lambda: {"success": True, "deleted": 2, "message": "Deleted 2 screenshots."},
    )

    result = agent.dispatcher.dispatch_result("screenshot delete_all_screenshots", confirmed=True)

    assert result is not None
    assert result.success is True
    assert result.output == "Deleted 2 screenshots."
    assert result.data["deleted"] == 2


def test_delete_screenshot_index_requires_confirmation_before_tool_runs(monkeypatch) -> None:
    agent = FridayAgent()
    screenshot_tool = agent.dispatcher.registry.get("delete_screenshot_index")
    assert screenshot_tool is not None
    called = False

    def fail_if_called(index):
        nonlocal called
        called = True
        raise AssertionError("delete_screenshot_index should not run before confirmation")

    monkeypatch.setattr(screenshot_tool, "function", fail_if_called)

    result = agent.dispatcher.dispatch_result("screenshot delete_screenshot_index 2")

    assert result is not None
    assert result.needs_confirmation is True
    assert result.output == "CONFIRMATION_REQUIRED:delete_screenshot_index:2"
    assert called is False


def test_delete_file_confirmation_result_includes_preview(monkeypatch, tmp_path) -> None:
    from backend.tools import files

    safe_root = tmp_path / "safe"
    target = safe_root / "folder"
    target.mkdir(parents=True)
    (target / "note.txt").write_text("keep", encoding="utf-8")
    monkeypatch.setattr(files, "_safe_roots", lambda: [safe_root.resolve()])
    monkeypatch.setattr(files, "_BLOCKED_SEGMENTS", ())

    agent = FridayAgent()
    action = f'files delete_file file_path="{target.as_posix()}" recursive=true'

    result = agent.dispatcher.dispatch_result(action)

    assert result is not None
    assert result.needs_confirmation is True
    assert result.output == f'CONFIRMATION_REQUIRED:delete_file:file_path="{target.as_posix()}" recursive=true'
    assert result.data["preview"]["is_dir"] is True
    assert result.data["preview"]["child_count"] == 1
    assert result.data["preview"]["total_entries"] == 1
    assert target.exists()


def test_dispatcher_validates_typed_tool_args_before_execution(monkeypatch) -> None:
    agent = FridayAgent()
    write_tool = agent.dispatcher.registry.get("write_file")
    assert write_tool is not None

    monkeypatch.setattr(
        write_tool,
        "function",
        lambda **_kwargs: (_ for _ in ()).throw(AssertionError("write_file should not execute")),
    )

    result = agent.dispatcher.dispatch('files write_file file_path="C:/Temp/note.txt"', confirmed=True)

    assert result.startswith("Could not write file: invalid arguments")
    assert "content" in result


def test_dispatcher_coerces_typed_tool_args(monkeypatch) -> None:
    agent = FridayAgent()
    cache_tool = agent.dispatcher.registry.get("download_from_cache")
    assert cache_tool is not None
    seen = []

    monkeypatch.setattr(
        cache_tool,
        "function",
        lambda index: seen.append(index) or {"success": True, "message": f"Downloaded {index}"},
    )

    result = agent.dispatcher.dispatch("download download_from_cache 2")

    assert result == "Downloaded 2"
    assert seen == [2]


def test_dispatcher_formats_tool_failures_without_raw_error_prefix(monkeypatch) -> None:
    agent = FridayAgent()
    delete_tool = agent.dispatcher.registry.get("delete_file")
    assert delete_tool is not None

    monkeypatch.setattr(
        delete_tool,
        "function",
        lambda file_path, recursive=False: {
            "success": False,
            "error": "Directories require recursive=true before deletion",
        },
    )

    result = agent.dispatcher.dispatch("files delete_file C:/Temp/example", confirmed=True)

    assert result == "Could not delete that file: Directories require recursive=true before deletion"


def test_dispatcher_formats_network_failures_as_helpful_user_message(monkeypatch) -> None:
    agent = FridayAgent()
    download_tool = agent.dispatcher.registry.get("download_file")
    assert download_tool is not None

    monkeypatch.setattr(
        download_tool,
        "function",
        lambda url, **kwargs: {
            "success": False,
            "error": "ConnectionError: Max retries exceeded with url",
        },
    )

    result = agent.dispatcher.dispatch("download download_file https://example.com/file.pdf")

    assert result == "There might be a connection issue. Please check your internet connection and try again."


def test_dispatcher_does_not_parse_url_query_string_as_keyword_args(monkeypatch) -> None:
    agent = FridayAgent()
    download_tool = agent.dispatcher.registry.get("download_file")
    assert download_tool is not None
    seen = []

    def fake_download(url, filename=None):
        seen.append((url, filename))
        return {"success": True, "message": f"Downloaded {url}", "path": "C:/Downloads/file.pdf"}

    monkeypatch.setattr(download_tool, "function", fake_download)

    result = agent.dispatcher.dispatch("download download_file https://example.com/file.pdf?token=abc")

    assert result == "Downloaded https://example.com/file.pdf?token=abc"
    assert seen == [("https://example.com/file.pdf?token=abc", None)]


def test_dispatcher_still_parses_known_keyword_args(monkeypatch) -> None:
    agent = FridayAgent()
    delete_tool = agent.dispatcher.registry.get("delete_file")
    assert delete_tool is not None
    seen = []

    def fake_delete(file_path, recursive=False):
        seen.append((file_path, recursive))
        return {"success": True, "message": "Deleted."}

    monkeypatch.setattr(delete_tool, "function", fake_delete)

    result = agent.dispatcher.dispatch(
        'files delete_file file_path="C:/Temp/folder" recursive=true',
        confirmed=True,
    )

    assert result == "Deleted."
    assert seen == [("C:/Temp/folder", True)]


def test_dispatcher_requires_confirmation_before_overwriting_file(tmp_path, monkeypatch) -> None:
    from backend.tools import files

    agent = FridayAgent()
    target = tmp_path / "note.txt"
    target.write_text("old", encoding="utf-8")
    monkeypatch.setattr(files, "_safe_roots", lambda: [tmp_path.resolve()])
    monkeypatch.setattr(files, "_BLOCKED_SEGMENTS", ())

    target_arg = target.as_posix()
    action = f'files write_file file_path="{target_arg}" content="new"'

    result = agent.dispatcher.dispatch(action)

    assert result == f'CONFIRMATION_REQUIRED:write_file:file_path="{target_arg}" content="new"'
    assert target.read_text(encoding="utf-8") == "old"

    confirmed = agent.dispatcher.dispatch(action, confirmed=True)

    assert confirmed == "Success."
    assert target.read_text(encoding="utf-8") == "new"


def test_dispatcher_allows_new_file_write_without_confirmation(tmp_path, monkeypatch) -> None:
    from backend.tools import files

    agent = FridayAgent()
    target = tmp_path / "new-note.txt"
    monkeypatch.setattr(files, "_safe_roots", lambda: [tmp_path.resolve()])
    monkeypatch.setattr(files, "_BLOCKED_SEGMENTS", ())

    result = agent.dispatcher.dispatch(f'files write_file file_path="{target.as_posix()}" content="hello"')

    assert result == "Success."
    assert target.read_text(encoding="utf-8") == "hello"


def test_dispatcher_uses_natural_automation_success_defaults(monkeypatch) -> None:
    agent = FridayAgent()
    click_tool = agent.dispatcher.registry.get("mouse_click")
    find_tool = agent.dispatcher.registry.get("find_and_click")
    assert click_tool is not None
    assert find_tool is not None

    monkeypatch.setattr(click_tool, "function", lambda x=None, y=None: {"success": True, "x": x, "y": y})
    monkeypatch.setattr(
        find_tool,
        "function",
        lambda text, **kwargs: {"success": True, "text": text, "x": 304, "y": 40},
    )

    assert agent.dispatcher.dispatch("automation mouse_click 304 40") == "Clicked."
    assert agent.dispatcher.dispatch("automation find_and_click submit_button") == "Clicked on submit button."


def test_dispatcher_requires_runtime_confirmation_for_delete_key(monkeypatch) -> None:
    agent = FridayAgent()
    press_tool = agent.dispatcher.registry.get("press_key")
    assert press_tool is not None
    calls: list[str] = []

    monkeypatch.setattr(
        press_tool,
        "function",
        lambda key: calls.append(key) or {"success": True, "key": key},
    )

    result = agent.dispatcher.dispatch("automation press_key delete")

    assert result == "CONFIRMATION_REQUIRED:press_key:delete"
    assert calls == []

    confirmed_result = agent.dispatcher.dispatch("automation press_key delete", confirmed=True)

    assert confirmed_result == "Pressed delete."
    assert calls == ["delete"]


def test_browser_navigation_window_tools_dispatch(monkeypatch) -> None:
    agent = FridayAgent()
    calls = []

    for name, message in {
        "reload_tab": "Reloading page.",
        "browser_back": "Going back.",
        "browser_forward": "Going forward.",
    }.items():
        tool = agent.dispatcher.registry.get(name)
        assert tool is not None
        monkeypatch.setattr(
            tool,
            "function",
            lambda _name=name, _message=message: calls.append(_name) or {
                "success": True,
                "message": _message,
            },
        )

    assert agent.dispatcher.dispatch("window reload_tab") == "Reloading page."
    assert agent.dispatcher.dispatch("window browser_back") == "Going back."
    assert agent.dispatcher.dispatch("window browser_forward") == "Going forward."
    assert calls == ["reload_tab", "browser_back", "browser_forward"]


def test_browser_page_window_tools_dispatch(monkeypatch) -> None:
    agent = FridayAgent()
    calls = []

    for name, message in {
        "focus_address_bar": "Address bar focused.",
        "copy_current_url": "Copied current page URL.",
    }.items():
        tool = agent.dispatcher.registry.get(name)
        assert tool is not None
        monkeypatch.setattr(
            tool,
            "function",
            lambda _name=name, _message=message: calls.append((_name, None)) or {
                "success": True,
                "message": _message,
            },
        )

    find_tool = agent.dispatcher.registry.get("browser_find_text")
    zoom_tool = agent.dispatcher.registry.get("browser_zoom")
    assert find_tool is not None
    assert zoom_tool is not None

    monkeypatch.setattr(
        find_tool,
        "function",
        lambda query: calls.append(("browser_find_text", query)) or {
            "success": True,
            "message": f"Searching this page for {query}.",
        },
    )
    monkeypatch.setattr(
        zoom_tool,
        "function",
        lambda direction="in": calls.append(("browser_zoom", direction)) or {
            "success": True,
            "message": "Resetting zoom.",
        },
    )

    assert agent.dispatcher.dispatch("window focus_address_bar") == "Address bar focused."
    assert agent.dispatcher.dispatch("window copy_current_url") == "Copied current page URL."
    assert agent.dispatcher.dispatch("window browser_find_text cats") == "Searching this page for cats."
    assert agent.dispatcher.dispatch("window browser_zoom reset") == "Resetting zoom."
    assert calls == [
        ("focus_address_bar", None),
        ("copy_current_url", None),
        ("browser_find_text", "cats"),
        ("browser_zoom", "reset"),
    ]


def test_dispatcher_requires_runtime_confirmation_for_cut_not_copy(monkeypatch) -> None:
    agent = FridayAgent()
    hotkey_tool = agent.dispatcher.registry.get("press_hotkey")
    assert hotkey_tool is not None
    calls: list[tuple[str, ...]] = []

    def fake_hotkey(*keys):
        calls.append(tuple(keys))
        return {"success": True, "keys": list(keys)}

    monkeypatch.setattr(hotkey_tool, "function", fake_hotkey)

    assert agent.dispatcher.dispatch("automation press_hotkey ctrl+x") == (
        "CONFIRMATION_REQUIRED:press_hotkey:ctrl+x"
    )
    assert calls == []

    assert agent.dispatcher.dispatch("automation press_hotkey ctrl+c") == "Pressed the shortcut."
    assert calls == [("ctrl", "c")]

    assert agent.dispatcher.dispatch("automation press_hotkey ctrl+x", confirmed=True) == "Pressed the shortcut."
    assert calls == [("ctrl", "c"), ("ctrl", "x")]
