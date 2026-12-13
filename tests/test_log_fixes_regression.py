"""Regression tests for production log fixes and refinement updates."""

import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

from backend.agent.core import FridayAgentCore
from backend.agent.reflection import _is_valid_behavioral_rule
from backend.tools.apps import snap_window
from backend.utils.neural_safeguards import apply_safeguards
from backend.voice.echo_filter import AcousticEchoFilter
from backend.voice.session import VoiceSessionManager


def test_echo_filter_catches_trailing_whisper_bleed_without_blocking_commands():
    ef = AcousticEchoFilter()
    ef.record_speech(
        "Screen 1: I'm looking at the YouTube homepage. "
        "There are no visible error messages or notable status alerts on the screen."
    )
    # Whisper misheard "or notable status alerts on the screen." right after TTS ended
    assert ef.is_echo("or mutable status items on the screen.") is True
    # Genuine short action commands remain protected
    assert ef.is_echo("scroll down") is False
    assert ef.is_echo("open youtube") is False


def test_snap_window_does_not_match_conversational_stopwords():
    fake_youtube = SimpleNamespace(title="YouTube - Brave", visible=True, isMinimized=False)
    with patch("backend.tools.apps._find_window", side_effect=lambda kw: fake_youtube if kw.lower() == "you" else None):
        res = snap_window(title_keyword="i asked you what do you see", position="maximize", monitor_index=0)
    assert res["success"] is False
    assert "No open window found" in res["error"]


def test_screen_question_with_preamble_routes_to_analyze_screen():
    agent = FridayAgentCore()
    mock_analyze = AsyncMock(return_value={"success": True, "analysis": "Screen 1 shows Brave."})
    with patch("backend.tools.vision.analyze_screen", mock_analyze):
        res = asyncio.run(agent.run_step("I asked you what do you see on the first screen"))
    assert res["success"] is True
    assert res["tools_called"] == ["analyze_screen"]
    mock_analyze.assert_awaited_once()


def test_empty_chat_response_on_question_delegates_to_reasoning():
    agent = FridayAgentCore()
    fake_msg = SimpleNamespace(content='[{"tool":"chat_response","args":{}}]', tool_calls=None)
    fake_resp = SimpleNamespace(choices=[SimpleNamespace(message=fake_msg)])
    with patch.object(agent, "_create_chat_completion", AsyncMock(return_value=fake_resp)), \
         patch.object(agent, "_execute_reasoning_model", AsyncMock(return_value="Yes, Cid Kagenou is from The Eminence in Shadow.")) as mock_reason:
        res = asyncio.run(agent.run_step("is Zed Kaganu from Eminence and Saddup."))
    assert res["success"] is True
    assert res["tools_called"] == ["delegate_to_reasoning_model"]
    assert "Cid Kagenou" in res["response"]
    mock_reason.assert_awaited_once()


def test_safeguards_normalize_press_shortcut_mute_and_play_music_browser():
    out_mute = apply_safeguards([{"tool": "press_shortcut", "args": {"action": "mute_audio"}}], "mute audio")
    assert out_mute == [{"tool": "mute_volume", "args": {}}]

    out_play = apply_safeguards(
        [{"tool": "play_music", "args": {"query": "Play Montagembachi in YouTube, Brave Browser"}}],
        "Play Montagembachi in YouTube, Brave Browser",
    )
    assert out_play[0]["tool"] == "play_music"
    assert out_play[0]["args"]["platform"] == "youtube"
    assert out_play[0]["args"]["browser"] == "brave"


def test_behavioral_rule_validator_rejects_code_and_scroll_confirm_rules():
    assert _is_valid_behavioral_rule("When checking if a window is maximized, use win32gui.GetWindowPlacement instead of IsZoomed.") is False
    assert _is_valid_behavioral_rule("When user requests scroll, always confirm direction before scrolling.") is False
    assert _is_valid_behavioral_rule("When asked about monitors, report each display cleanly.") is True


def test_cacheable_command_guard_rejects_noise_and_partial_and_clauses():
    ok = {"success": True, "terminal_verified": True}
    assert FridayAgentCore._is_cacheable_command("set", [{"name": "set_system_theme", "arguments": {"theme": "light"}}], ok) is False
    assert FridayAgentCore._is_cacheable_command(
        "close whatsapp and firefox",
        [{"name": "close_app", "arguments": {"name": "whatsapp"}}],
        ok,
    ) is False
    assert FridayAgentCore._is_cacheable_command(
        "pause",
        [{"name": "media_play_pause", "arguments": {}}],
        ok,
    ) is True


def test_press_shortcut_mute_audio_delegates_cleanly():
    from backend.tools.gui import press_shortcut
    with patch("backend.tools.desktop.mute_volume", return_value={"success": True, "message": "Muted"}) as mock_mute:
        res = press_shortcut(action="mute_audio")
    assert res["success"] is True
    mock_mute.assert_called_once()


def test_voice_session_standby_fillers_and_trailing_wake_word():
    from backend.agent.core import friday_agent
    from backend.server.websocket_manager import ws_manager
    from backend.voice.kokoro_tts import kokoro_tts

    mgr = VoiceSessionManager()
    with patch.object(ws_manager, "broadcast", AsyncMock()), \
         patch.object(kokoro_tts, "speak_stream_async", AsyncMock()), \
         patch.object(kokoro_tts, "interrupt", MagicMock()):
        res1 = asyncio.run(mgr.handle_user_utterance("nothing, just standby", speak=False, source="voice"))
        assert res1["action"] == "standby"
        assert mgr._standby_mode is True

        # Wake up with trailing wake word -> executes stripped command instead of dropping it
        with patch.object(friday_agent, "run_step", AsyncMock(return_value={"success": True, "response": "Done.", "tools_called": ["media_play_pause"]})) as mock_run:
            res2 = asyncio.run(mgr.handle_user_utterance("Pause the media, Friday", speak=False, source="voice"))
        assert res2["response"] == "Done."
        mock_run.assert_awaited_once()
        assert mock_run.call_args.args[0] == "Pause the media"


def test_voice_flow_wake_keep_listening_barge_in_standby_wait():
    from backend.agent.core import friday_agent
    from backend.server.websocket_manager import ws_manager
    from backend.voice.kokoro_tts import kokoro_tts

    mgr = VoiceSessionManager()
    with patch.object(ws_manager, "broadcast", AsyncMock()), \
         patch.object(kokoro_tts, "speak_stream_async", AsyncMock()), \
         patch.object(kokoro_tts, "interrupt", MagicMock()):
        # 1. Cold start requires wake word
        r0 = asyncio.run(mgr.handle_user_utterance("scroll down", speak=False, source="voice"))
        assert r0["action"] == "ignored_no_wake_word"

        # 2. Wake word activates and executes command
        with patch.object(friday_agent, "run_step", AsyncMock(return_value={"success": True, "response": "Scrolled down.", "tools_called": ["scroll_desktop"]})) as mock_run:
            r1 = asyncio.run(mgr.handle_user_utterance("Hey Friday, scroll down", speak=False, source="voice"))
            assert r1["response"] == "Scrolled down."
            assert mock_run.call_args.args[0] == "scroll down"

            # 3. Keeps listening continuously across follow-up turns even if time advances
            mgr._last_wake_time -= 600.0
            r2 = asyncio.run(mgr.handle_user_utterance("open notepad", speak=False, source="voice"))
            assert r2["response"] == "Scrolled down."

        # 4. Barge-in during TTS keeps session active (not standby)
        asyncio.run(mgr.on_barge_in(reason="user_utterance"))
        assert mgr._standby_mode is False

        # 5. Standby locks session until next wake word
        r3 = asyncio.run(mgr.handle_user_utterance("standby", speak=False, source="voice"))
        assert r3["action"] == "standby"
        assert mgr._standby_mode is True

        r4 = asyncio.run(mgr.handle_user_utterance("open notepad", speak=False, source="voice"))
        assert r4["action"] == "ignored_no_wake_word"

        # 6. Wake word wakes it again
        r5 = asyncio.run(mgr.handle_user_utterance("Hey Friday", speak=False, source="voice"))
        assert r5["action"] == "wake_acknowledged"
        assert mgr._standby_mode is False


def test_stt_transcript_normalization_variants():
    from backend.voice.engine import VoicePipelineEngine
    eng = VoicePipelineEngine()
    assert eng._clean_and_normalize_transcript("take, drave to 3rd screen") == "take, Brave to 3rd screen"
    assert eng._clean_and_normalize_transcript("open anti gravity") == "open Antigravity"
    assert eng._clean_and_normalize_transcript("stand by for now") == "standby for now"


def test_trailing_standby_locks_before_slow_agent_and_blocks_double_toggle():
    from backend.agent.core import friday_agent
    from backend.server.websocket_manager import ws_manager
    from backend.voice.kokoro_tts import kokoro_tts

    mgr = VoiceSessionManager()
    mgr._standby_mode = False
    mgr._last_wake_time = 9999999999.0  # already awake

    async def scenario():
        started = asyncio.Event()
        release = asyncio.Event()
        calls = []

        async def slow_run_step(query, **kwargs):
            calls.append(query)
            started.set()
            await release.wait()
            return {"success": True, "response": "Done.", "tools_called": ["media_play_pause"]}

        with patch.object(ws_manager, "broadcast", AsyncMock()), \
             patch.object(kokoro_tts, "speak_stream_async", AsyncMock()), \
             patch.object(kokoro_tts, "interrupt", MagicMock()), \
             patch.object(friday_agent, "run_step", side_effect=slow_run_step):
            t1 = asyncio.create_task(
                mgr.handle_user_utterance("So, resume the media, and standby.", speak=False, source="voice")
            )
            await started.wait()
            # Trailing standby must already lock out overlapping follow-ups before run_step finishes
            assert mgr._standby_mode is True
            r_dup = await mgr.handle_user_utterance("Resume the video and standby.", speak=False, source="voice")
            assert r_dup["action"] == "ignored_no_wake_word"

            release.set()
            r1 = await t1
            assert r1["response"] == "Done. Standing by."
            assert calls == ["So, resume the media"]
            assert mgr._standby_mode is True

    asyncio.run(scenario())


def test_discourse_filler_normalization_and_media_fast_path():
    from backend.memory.store import memory_store
    from backend.agent.task_controller import task_controller

    assert memory_store.normalize_command_query("So, resume the media") == "resume the media"
    assert memory_store.normalize_command_query("Well, pause the video.") == "pause the video"

    agent = FridayAgentCore()
    fake_exec = AsyncMock(return_value={
        "success": True,
        "executed_actions": ["media_play_pause"],
        "task_id": "t_media",
        "recovery_history": [],
    })
    with patch.object(task_controller, "execute_task", fake_exec):
        res = asyncio.run(agent.run_step("So, resume the media"))
    assert res["success"] is True
    assert res["tools_called"] == ["media_play_pause"]
    fake_exec.assert_awaited_once()


def test_tts_natural_preprocessing_and_voice_resolution():
    import numpy as np
    from backend.voice.kokoro_tts import KokoroTTSEngine

    tts = KokoroTTSEngine()
    spoken = tts._clean_speech_text(
        "Summary:\n- Screen: 1920x1080 — OK\n- Saved D:\\Friday\\report.pdf (15ms, 2GB)!"
    )
    assert "1920 by 1080" in spoken
    assert "15 milliseconds" in spoken
    assert "2 gigabytes" in spoken
    assert "D:\\" not in spoken
    assert "report.pdf" in spoken

    ava = tts.resolve_voice_by_name("Ava")
    assert ava is not None and ava["id"] == "en-US-AvaMultilingualNeural"

    chunks = tts._split_into_spoken_sentences(
        "Hello Dr. Smith! The weather in New York is 72.5 degrees. It is sunny today. Would you like to go out?"
    )
    assert len(chunks) == 4
    assert isinstance(tts.speed, float) and np.isfinite(tts.speed)


def test_instant_close_app_allows_browsers_while_kill_process_stays_gated():
    from backend.server.policy import SafetyPolicyEngine, PolicyDecision
    from backend.tools import apps as apps_mod

    policy = SafetyPolicyEngine()
    # Explicit close_app on browsers is allowed immediately without confirmation
    for browser in ("chrome", "chrome.exe", "msedge", "brave", "firefox"):
        dec, _ = policy.evaluate("close_app", {"app_name": browser})
        assert dec == PolicyDecision.ALLOW

    # Forced kill_process on browsers still requires confirmation, and OS processes stay denied
    dec_kill, _ = policy.evaluate("kill_process", {"process_name": "chrome.exe"})
    assert dec_kill == PolicyDecision.CONFIRMATION_REQUIRED
    dec_sys, _ = policy.evaluate("close_app", {"app_name": "explorer.exe", "confirmed": True})
    assert dec_sys == PolicyDecision.DENY

    # Registered close_app passes allow_browser_close=True while direct close_window still refuses
    with patch.object(apps_mod, "close_window", return_value={"success": True}) as mock_cw:
        res = apps_mod.close_app(app_name="chrome")
    assert res["success"] is True
    assert mock_cw.call_args.kwargs.get("allow_browser_close") is True
    assert mock_cw.call_args.kwargs.get("title_keyword") == "chrome"

    refused = apps_mod.close_window(app_name="chrome")
    assert refused["success"] is False
