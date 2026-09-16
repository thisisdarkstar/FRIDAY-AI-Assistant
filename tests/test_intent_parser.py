"""
Tests for Semantic Intent & Slot Parser
"""

import pytest
from backend.agent.intent_parser import intent_parser, ParsedIntent


def test_intent_parser_open_youtube_default_browser():
    res = intent_parser.parse("open youtube")
    assert res is not None
    assert res.domain == "browser"
    assert res.action == "open_default_browser"
    assert "youtube.com" in res.target
    assert res.target_app is None


def test_intent_parser_open_youtube_on_brave():
    res = intent_parser.parse("open youtube on brave")
    assert res is not None
    assert res.domain == "browser"
    assert res.action == "navigate_on_browser"
    assert "youtube.com" in res.target
    assert res.target_app == "brave"
    assert res.parameters.get("executable") == "brave.exe"


def test_intent_parser_voice_punctuations_and_app_suffixes():
    # User's exact voice transcriptions from logs
    r1 = intent_parser.parse("Open YouTube on Brave browser.")
    assert r1 is not None
    assert r1.action == "navigate_on_browser"
    assert "youtube.com" in r1.target
    assert r1.target_app == "brave"

    r2 = intent_parser.parse("Tube on Brave.")
    assert r2 is not None
    assert r2.action == "navigate_on_browser"
    assert "youtube.com" in r2.target
    assert r2.target_app == "brave"

    r3 = intent_parser.parse("open reddit in chrome!")
    assert r3 is not None
    assert r3.action == "navigate_on_browser"
    assert r3.target_app == "chrome"


def test_launch_app_flexible_arguments():
    from backend.tools.apps import launch_app
    from unittest.mock import patch

    with patch("subprocess.Popen") as mock_popen:
        res = launch_app(app_name="brave", target_url="https://www.youtube.com", confirmed=True)
        assert res["success"] is True
        assert res["browser"] == "brave"
        assert res["target"] == "https://www.youtube.com"
        mock_popen.assert_called_once()


def test_intent_parser_open_reddit_in_chrome():
    res = intent_parser.parse("open reddit in chrome")
    assert res is not None
    assert res.domain == "browser"
    assert res.action == "navigate_on_browser"
    assert "reddit.com" in res.target
    assert res.target_app == "chrome"
    assert res.parameters.get("executable") == "chrome.exe"


def test_intent_parser_tab_manipulations():
    # Reopen tab
    r1 = intent_parser.parse("reopen tab")
    assert r1 is not None
    assert r1.action == "reopen_tab"

    r1_alt = intent_parser.parse("reopen closed tab")
    assert r1_alt is not None
    assert r1_alt.action == "reopen_tab"

    # Shift tab
    r2 = intent_parser.parse("shift tab right")
    assert r2 is not None
    assert r2.action == "shift_tab"
    assert r2.parameters.get("direction") == "right"

    r2_left = intent_parser.parse("move tab to the left")
    assert r2_left is not None
    assert r2_left.action == "shift_tab"
    assert r2_left.parameters.get("direction") == "left"

    # Jump to tab index
    r3 = intent_parser.parse("go to tab 3")
    assert r3 is not None
    assert r3.action == "jump_tab"
    assert r3.parameters.get("index") == 3

    r3_last = intent_parser.parse("switch to tab last")
    assert r3_last is not None
    assert r3_last.action == "jump_tab"
    assert r3_last.parameters.get("index") == 9

    # Mute tab
    r4 = intent_parser.parse("mute tab")
    assert r4 is not None
    assert r4.action == "mute_tab"

    # Duplicate tab
    r5 = intent_parser.parse("duplicate tab")
    assert r5 is not None
    assert r5.action == "duplicate_tab"


def test_intent_parser_window_management():
    # Show desktop
    r1 = intent_parser.parse("show desktop")
    assert r1 is not None
    assert r1.action == "show_desktop"

    # Maximize
    r2 = intent_parser.parse("maximize window")
    assert r2 is not None
    assert r2.action == "maximize"

    # Snap
    r3 = intent_parser.parse("snap discord to left on monitor 2")
    assert r3 is not None
    assert r3.action == "snap"
    assert r3.target == "discord"
    assert r3.parameters.get("position") == "left"
    assert r3.parameters.get("monitor_index") == 2


def test_intent_parser_system_controls():
    # Shutdown (requires confirmation)
    r1 = intent_parser.parse("shut down the computer")
    assert r1 is not None
    assert r1.action == "shutdown"
    assert r1.parameters.get("requires_confirmation") is True

    # Restart (requires confirmation)
    r2 = intent_parser.parse("restart the pc")
    assert r2 is not None
    assert r2.action == "restart"
    assert r2.parameters.get("requires_confirmation") is True

    # Lock workstation
    r3 = intent_parser.parse("lock the pc")
    assert r3 is not None
    assert r3.action == "lock"


def test_intent_parser_media():
    # Now playing
    r1 = intent_parser.parse("what song is this")
    assert r1 is not None
    assert r1.action == "get_now_playing"

    # App specific volume
    r2 = intent_parser.parse("set spotify volume to 40")
    assert r2 is not None
    assert r2.action == "set_app_volume"
    assert r2.target == "spotify"
    assert r2.parameters.get("level") == 40


@pytest.mark.anyio
async def test_planner_open_youtube_on_brave_fast_path():
    from backend.agent.planner import TaskPlanner
    from backend.agent.state import WorldState

    planner = TaskPlanner()
    plan = await planner.create_plan("open youtube on brave", WorldState())
    assert plan is not None
    assert len(plan.steps) == 1
    step = plan.steps[0]
    assert step.action_name == "launch_app"
    assert step.arguments.get("browser") == "brave"
    assert "youtube.com" in step.arguments.get("app_name_or_path")


@pytest.mark.anyio
async def test_planner_tab_reopen_and_shift_fast_path():
    from backend.agent.planner import TaskPlanner
    from backend.agent.state import WorldState

    planner = TaskPlanner()
    # Reopen
    p1 = await planner.create_plan("reopen tab", WorldState())
    assert p1 is not None
    assert p1.steps[0].action_name == "browser_tab_action"
    assert p1.steps[0].arguments.get("action") == "reopen"

    # Shift right
    p2 = await planner.create_plan("shift tab right", WorldState())
    assert p2 is not None
    assert p2.steps[0].action_name == "browser_tab_action"
    assert p2.steps[0].arguments.get("action") == "shift"
    assert p2.steps[0].arguments.get("direction") == "right"

    # Jump to tab 3
    p3 = await planner.create_plan("go to tab 3", WorldState())
    assert p3 is not None
    assert p3.steps[0].action_name == "browser_tab_action"
    assert p3.steps[0].arguments.get("action") == "jump"
    assert p3.steps[0].arguments.get("index") == 3


@pytest.mark.anyio
async def test_planner_show_desktop_fast_path():
    from backend.agent.planner import TaskPlanner
    from backend.agent.state import WorldState

    planner = TaskPlanner()
    p = await planner.create_plan("show desktop", WorldState())
    assert p is not None
    assert p.steps[0].action_name == "show_desktop"


def test_intent_parser_rich_media_playback():
    # 1. "Play Tiki Tiki on YouTube on Brave."
    r1 = intent_parser.parse("Play Tiki Tiki on YouTube on Brave.")
    assert r1 is not None
    assert r1.action == "play_youtube"
    assert r1.target == "tiki tiki"
    assert r1.target_app == "brave"

    # 2. "Play Tiki Tiki funk on YouTube. Brave."
    r2 = intent_parser.parse("Play Tiki Tiki funk on YouTube. Brave.")
    assert r2 is not None
    assert r2.action == "play_youtube"
    assert r2.target == "tiki tiki funk"
    assert r2.target_app == "brave"

    # 3. "Open Brave then play Tiki Tiki on YouTube."
    r3 = intent_parser.parse("Open Brave then play Tiki Tiki on YouTube.")
    assert r3 is not None
    assert r3.action == "play_youtube"
    assert r3.target == "tiki tiki"
    assert r3.target_app == "brave"

    # 4. "Open Cocomelon on YouTube."
    r4 = intent_parser.parse("Open Cocomelon on YouTube.")
    assert r4 is not None
    assert r4.action == "play_youtube"
    assert r4.target == "cocomelon"

    # 5. "Pokémon on YouTube."
    r5 = intent_parser.parse("Pokémon on YouTube.")
    assert r5 is not None
    assert r5.action == "play_youtube"
    assert r5.target == "pokémon"

    # 6. "Play any Brazilian funk on YouTube."
    r6 = intent_parser.parse("Play any Brazilian funk on YouTube.")
    assert r6 is not None
    assert r6.action == "play_youtube"
    assert r6.target == "any brazilian funk"


@pytest.mark.anyio
async def test_planner_play_youtube_on_brave_fast_path():
    from backend.agent.planner import TaskPlanner
    from backend.agent.state import WorldState

    planner = TaskPlanner()
    plan = await planner.create_plan("Play Tiki Tiki on YouTube on Brave.", WorldState())
    assert plan is not None
    assert len(plan.steps) == 1
    step = plan.steps[0]
    assert step.action_name == "launch_app"
    assert step.arguments.get("browser") == "brave"
    assert (
        "youtube.com/watch?v=" in step.arguments.get("target_url").lower()
        or "youtube.com/results?search_query=tiki+tiki" in step.arguments.get("target_url").lower()
    )


def test_search_in_browser_platform_and_browser():
    from unittest.mock import patch
    from backend.tools.apps import search_in_browser

    with patch("backend.tools.apps.launch_app") as mock_launch:
        res = search_in_browser(query="Tiki Tiki", platform="youtube", browser="brave")
        assert res["success"] is True
        assert res["engine"] == "youtube"
        assert res["browser"] == "brave"
        assert "youtube.com/results?search_query=tiki+tiki" in res["url"].lower()
        mock_launch.assert_called_once_with(app_name_or_path="brave", target_url=res["url"])


@pytest.mark.anyio
async def test_browse_interactive_task_flexible_kwargs():
    from unittest.mock import AsyncMock, patch
    from backend.tools.browser_agent import browser_agent

    with patch.object(browser_agent, "navigate", new_callable=AsyncMock) as mock_nav, \
         patch.object(browser_agent, "get_dom_snapshot", new_callable=AsyncMock) as mock_snap:
        mock_snap.return_value = {"success": True, "title": "Test", "url": "https://test.com", "snapshot": ""}
        
        # Test calling with 'task' keyword argument instead of positional 'task_prompt'
        with patch("backend.agent.core.friday_agent.raw_completion", new_callable=AsyncMock) as mock_complete:
            mock_complete.return_value = '{"action": "complete", "final_answer": "Done"}'
            res = await browser_agent.browse_interactive_task(task="Open YouTube and play Tiki Tiki Funk")
            assert res["success"] is True
            assert res["final_answer"] == "Done"


def test_intent_parser_compound_service_and_browser_media():
    # 1. "Open YouTube on Brave and play Cocomelon."
    r1 = intent_parser.parse("Open YouTube on Brave and play Cocomelon.")
    assert r1 is not None
    assert r1.action == "play_youtube"
    assert r1.target == "cocomelon"
    assert r1.target_app == "brave"

    # 2. "Open YouTube on Brave then play Cocomelon."
    r2 = intent_parser.parse("Open YouTube on Brave then play Cocomelon.")
    assert r2 is not None
    assert r2.action == "play_youtube"
    assert r2.target == "cocomelon"
    assert r2.target_app == "brave"

    # 3. "Open YouTube and play Cocomelon on Brave."
    r3 = intent_parser.parse("Open YouTube and play Cocomelon on Brave.")
    assert r3 is not None
    assert r3.action == "play_youtube"
    assert r3.target == "cocomelon"
    assert r3.target_app == "brave"

    # 4. "Open YouTube and play Cocomelon." (default browser / Playwright)
    r4 = intent_parser.parse("Open YouTube and play Cocomelon.")
    assert r4 is not None
    assert r4.action == "play_youtube"
    assert r4.target == "cocomelon"
    assert r4.target_app is None

    # 5. "Play Cocomelon on Brave."
    r5 = intent_parser.parse("Play Cocomelon on Brave.")
    assert r5 is not None
    assert r5.action == "play_youtube"
    assert r5.target == "cocomelon"
    assert r5.target_app == "brave"

    # 6. "Search Cocomelon on YouTube on Brave and play it."
    r6 = intent_parser.parse("Search Cocomelon on YouTube on Brave and play it.")
    assert r6 is not None
    assert r6.action == "play_youtube"
    assert r6.target == "cocomelon"
    assert r6.target_app == "brave"

    # 7. "Go to YouTube on Brave and search for Cocomelon."
    r7 = intent_parser.parse("Go to YouTube on Brave and search for Cocomelon.")
    assert r7 is not None
    assert r7.action == "play_youtube"
    assert r7.target == "cocomelon"
    assert r7.target_app == "brave"


@pytest.mark.anyio
async def test_planner_compound_youtube_on_brave_fast_path():
    from backend.agent.planner import TaskPlanner
    from backend.agent.state import WorldState

    planner = TaskPlanner()
    plan = await planner.create_plan("Open YouTube on Brave and play Cocomelon.", WorldState())
    assert plan is not None
    assert len(plan.steps) == 1
    step = plan.steps[0]
    assert step.action_name == "launch_app"
    assert step.arguments.get("browser") == "brave"
    assert (
        "youtube.com/watch?v=" in step.arguments.get("target_url").lower()
        or "youtube.com/results?search_query=cocomelon" in step.arguments.get("target_url").lower()
    )


@pytest.mark.anyio
async def test_mcp_bridge_hallucinated_youtube_alias():
    from backend.tools.mcp_bridge import mcp_bridge
    from unittest.mock import patch

    with patch("backend.tools.apps.launch_app") as mock_launch:
        mock_launch.return_value = {"success": True, "message": "Launched"}
        res = await mcp_bridge.call_tool("youtube", {"play": {"query": "Cocomelon"}})
        assert res["success"] is True
        assert "Searched and playing" in res["message"]
        assert "cocomelon" in res["message"].lower()



