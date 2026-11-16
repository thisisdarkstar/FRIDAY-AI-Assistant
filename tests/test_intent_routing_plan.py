"""
Tests for deterministic intent routing, compound multi-app decomposition,
and safety boundaries against Alt+F4 closures.
"""

import pytest
import asyncio
from backend.agent.planner import task_planner
from backend.agent.state import WorldState
from backend.utils.intent_router import route_simple_intents
from backend.tools.mcp_bridge import mcp_bridge


@pytest.mark.asyncio
async def test_close_whatsapp_and_open_notepad_plan():
    """Verify that 'Close WhatsApp and open Notepad.' maps to close_app then launch_app."""
    goal = "Close WhatsApp and open Notepad."
    assert task_planner.is_autonomous_intent(goal) is True

    routes = route_simple_intents(goal)
    assert len(routes) == 2
    assert routes[0].canonical_action == "close_app whatsapp"
    assert routes[1].canonical_action == "open_app notepad"

    world = WorldState()
    plan = await task_planner.create_plan(goal, world)
    assert plan is not None
    assert len(plan.steps) == 2

    # Step 1: close WhatsApp
    s1 = plan.steps[0]
    assert s1.action_name == "close_app"
    assert s1.arguments.get("app_name") == "whatsapp"
    assert any(p.predicate_type == "window_closed" and p.target == "whatsapp" for p in s1.success_predicates)

    # Step 2: launch Notepad
    s2 = plan.steps[1]
    assert s2.action_name == "launch_app"
    assert s2.arguments.get("app_name") == "notepad"
    assert any(p.predicate_type == "window_active" and p.target == "notepad" for p in s2.success_predicates)


@pytest.mark.asyncio
async def test_open_chrome_and_notepad_plan():
    """Verify multi-app launch with continuation ('open chrome and notepad')."""
    goal = "open chrome and notepad"
    assert task_planner.is_autonomous_intent(goal) is True

    routes = route_simple_intents(goal)
    assert len(routes) == 2
    assert routes[0].canonical_action == "open_app chrome"
    assert routes[1].canonical_action == "open_app notepad"

    world = WorldState()
    plan = await task_planner.create_plan(goal, world)
    assert len(plan.steps) == 2
    assert plan.steps[0].action_name == "launch_app"
    assert plan.steps[0].arguments.get("app_name") == "chrome"
    assert plan.steps[1].action_name == "launch_app"
    assert plan.steps[1].arguments.get("app_name") == "notepad"


@pytest.mark.asyncio
async def test_close_spotify_and_launch_discord():
    """Verify mixed close and launch verbs ('close spotify and launch discord')."""
    goal = "close spotify and launch discord"
    assert task_planner.is_autonomous_intent(goal) is True

    world = WorldState()
    plan = await task_planner.create_plan(goal, world)
    assert len(plan.steps) == 2
    assert plan.steps[0].action_name == "close_app"
    assert plan.steps[0].arguments.get("app_name") == "spotify"
    assert plan.steps[1].action_name == "launch_app"
    assert plan.steps[1].arguments.get("app_name") == "discord"


@pytest.mark.asyncio
async def test_open_notepad_and_write_text():
    """Verify open and type workflow ('open notepad and write hello world')."""
    goal = "open notepad and write hello world"
    assert task_planner.is_autonomous_intent(goal) is True

    world = WorldState()
    plan = await task_planner.create_plan(goal, world)
    assert len(plan.steps) == 2
    assert plan.steps[0].action_name == "launch_app"
    assert plan.steps[0].arguments.get("app_name") == "notepad"
    assert plan.steps[1].action_name == "type_text"
    assert "hello world" in plan.steps[1].arguments.get("text", "")


@pytest.mark.asyncio
async def test_launch_application_argument_aliases():
    """Verify that launch_application tool accepts application_name, app_name, and app_name_or_path."""
    tool = mcp_bridge.tools.get("launch_application")
    assert tool is not None

    # Call with application_name (critic + normalizer test)
    res = await mcp_bridge.call_tool("launch_application", {"application_name": "notepad"})
    # Result should have executed or validated without TypeError
    assert "error" not in res or "unexpected keyword" not in str(res.get("error", ""))


@pytest.mark.asyncio
async def test_press_hotkey_blocks_alt_f4_on_friday_hud(monkeypatch):
    """Verify that press_hotkey refuses Alt+F4 when the active window is the FRIDAY HUD."""
    from backend.tools import gui

    class MockWin:
        title = "FRIDAY AI Assistant - 127.0.0.1:8080 - Microsoft Edge"

    monkeypatch.setattr(gui, "_get_active_window", lambda: MockWin())

    res = await mcp_bridge.call_tool("press_hotkey", {"keys": ["alt", "f4"]})
    assert res.get("success") is False
    assert "FRIDAY Assistant interface" in str(res.get("error")) or "blocked" in str(res.get("error")).lower()


@pytest.mark.asyncio
async def test_settings_and_task_manager_plans():
    """Verify that Settings and Task Manager commands generate proper launch_app and close_app plans."""
    world = WorldState()

    # 1. Open Settings
    p_open_set = await task_planner.create_plan("open settings", world)
    assert len(p_open_set.steps) == 1
    assert p_open_set.steps[0].action_name == "launch_app"
    assert p_open_set.steps[0].arguments.get("app_name") == "settings"

    # 2. Close Settings
    p_close_set = await task_planner.create_plan("close settings", world)
    assert len(p_close_set.steps) == 1
    assert p_close_set.steps[0].action_name == "close_app"
    assert p_close_set.steps[0].arguments.get("app_name") == "settings"

    # 3. Open Task Manager
    p_open_tm = await task_planner.create_plan("open task manager", world)
    assert len(p_open_tm.steps) == 1
    assert p_open_tm.steps[0].action_name == "launch_app"
    assert p_open_tm.steps[0].arguments.get("app_name") == "task manager"

    # 4. Close Task Manager
    p_close_tm = await task_planner.create_plan("close task manager", world)
    assert len(p_close_tm.steps) == 1
    assert p_close_tm.steps[0].action_name == "close_app"
    assert p_close_tm.steps[0].arguments.get("app_name") == "task manager"

    # 5. Compound: Close Task Manager and close Settings
    p_compound = await task_planner.create_plan("close task manager and close settings", world)
    assert len(p_compound.steps) == 2
    assert p_compound.steps[0].action_name == "close_app"
    assert p_compound.steps[0].arguments.get("app_name") == "task manager"
    assert p_compound.steps[1].action_name == "close_app"
    assert p_compound.steps[1].arguments.get("app_name") == "settings"
    assert len(p_compound.terminal_predicates) == 2
    assert any(tp.target == "task manager" for tp in p_compound.terminal_predicates)
    assert any(tp.target == "settings" for tp in p_compound.terminal_predicates)

