"""
Unit tests for UnifiedObserver diffing/stale-state detection and GoalVerifier contract verification.
"""

import os
import tempfile
import pytest
from backend.agent.state import WorldState, WindowInfo, BrowserState, UIControlInfo, TaskStep
from backend.agent.observer import UnifiedObserver
from backend.agent.verifier import GoalVerifier
from backend.agent.contracts import (
    SemanticToolContract,
    ActionEnvironment,
    RiskLevel
)


def test_compute_state_delta_and_stale_detection():
    """Verify that compute_state_delta accurately identifies changes and stale states."""
    s1 = WorldState(
        active_window=WindowInfo(title="Google Chrome - New Tab"),
        browser=BrowserState(is_available=True, active_tab_url="https://google.com"),
        controls=[UIControlInfo(name="Search")]
    )

    # Identical state -> must be stale
    s2 = WorldState(
        active_window=WindowInfo(title="Google Chrome - New Tab"),
        browser=BrowserState(is_available=True, active_tab_url="https://google.com"),
        controls=[UIControlInfo(name="Search")]
    )

    delta = UnifiedObserver.compute_state_delta(s1, s2)
    assert delta["is_stale"] is True
    assert delta["window_changed"] is False
    assert delta["browser_changed"] is False
    assert UnifiedObserver.is_state_stale(s1, s2) is True

    # State with URL changed -> must not be stale
    s3 = WorldState(
        active_window=WindowInfo(title="YouTube"),
        browser=BrowserState(is_available=True, active_tab_url="https://youtube.com", is_media_playing=True),
        controls=[UIControlInfo(name="Search"), UIControlInfo(name="Play")]
    )

    delta3 = UnifiedObserver.compute_state_delta(s1, s3)
    assert delta3["is_stale"] is False
    assert delta3["browser_changed"] is True
    assert delta3["window_changed"] is True
    assert delta3["media_changed"] is True
    assert delta3["media_playing"] is True
    assert "Play" in delta3["controls_added"]
    assert UnifiedObserver.is_state_stale(s1, s3) is False


def test_verifier_contract_effects():
    """Verify GoalVerifier against SemanticToolContract expected effects."""
    async def _test():
        verifier = GoalVerifier()

        contract = SemanticToolContract(
            tool_name="browser_open",
            description="Opens browser",
            environment=ActionEnvironment.BROWSER,
            expected_effects={"browser_open": True}
        )

        # World state without browser open -> should fail effect check
        world_no_browser = WorldState(
            active_window=WindowInfo(title="Notepad"),
            browser=BrowserState(is_available=False),
            all_windows=[WindowInfo(title="Notepad")]
        )
        ok, err = await verifier.verify_contract_effects(contract, None, world_no_browser, {})
        assert ok is False
        assert "Expected browser to be open" in err

        # World state with browser open -> should pass
        world_browser = WorldState(
            active_window=WindowInfo(title="Chrome"),
            browser=BrowserState(is_available=True, active_tab_url="https://google.com"),
            all_windows=[WindowInfo(title="Chrome")]
        )
        ok, err = await verifier.verify_contract_effects(contract, None, world_browser, {})
        assert ok is True
        assert err is None

    import asyncio
    asyncio.run(_test())


def test_verifier_file_exists_effect():
    """Verify file_exists effect check."""
    async def _test():
        verifier = GoalVerifier()

        contract = SemanticToolContract(
            tool_name="write_file",
            description="Writes a file",
            environment=ActionEnvironment.FILESYSTEM,
            expected_effects={"file_exists": True}
        )

        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp_path = tmp.name

        try:
            world = WorldState()
            # Non-existent file
            ok, err = await verifier.verify_contract_effects(
                contract, None, world, {"path": "non_existent_fake_path_xyz.txt"}
            )
            assert ok is False

            # Existing file
            ok, err = await verifier.verify_contract_effects(
                contract, None, world, {"path": tmp_path}
            )
            assert ok is True
        finally:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)

    import asyncio
    asyncio.run(_test())
