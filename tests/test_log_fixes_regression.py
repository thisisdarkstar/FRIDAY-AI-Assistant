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


def test_echo_filter_never_drops_confirmations_or_repeated_commands():
    ef = AcousticEchoFilter()
    ef.record_speech("Are you sure you want me to proceed with Send WhatsApp Message? Say yes to confirm or no to cancel.")
    assert ef.is_echo("Yes, yes.") is False
    assert ef.is_echo("Yes.") is False
    assert ef.is_echo("Confirm") is False
    assert ef.is_echo("Send WhatsApp message.") is False
    assert ef.is_echo("Send WhatsApp message to Arnab.") is False


def test_memory_followup_escalation_and_grounded_recipient_and_yes_yes_confirm():
    from backend.agent.core import ModelSnapshot
    from backend.tools.mcp_bridge import mcp_bridge
    from backend.server.websocket_manager import ws_manager
    from backend.voice.kokoro_tts import kokoro_tts

    agent = FridayAgentCore()
    # Grounding check prevents invented recipients like Alice on bare "WhatsApp"
    assert agent._has_grounded_messaging_recipient(
        "send_whatsapp_message", {"contact": "Alice", "message": "Hello"}, "WhatsApp", []
    ) is False
    assert agent._has_grounded_messaging_recipient(
        "send_whatsapp_message", {"contact": "Darjeeting", "message": "Hi"}, "proceed with that",
        [{"role": "user", "content": "Send WhatsApp message to Darjeeting asking how are you"}]
    ) is True

    # Memory follow-up escalates with history injected instead of stateless 2-message payload
    captured_messages = []
    async def fake_completion(snapshot=None, **kwargs):
        captured_messages.append(kwargs.get("messages", []))
        msg = MagicMock()
        msg.content = "Sent WhatsApp message to Darjeeting."
        msg.tool_calls = None
        choice = MagicMock()
        choice.message = msg
        resp = MagicMock()
        resp.choices = [choice]
        return resp

    hist = [
        {"role": "user", "content": "Send WhatsApp message to Darjeeting asking how are you"},
        {"role": "assistant", "content": "Are you sure you want me to proceed with Send WhatsApp Message? [Pending action: send_whatsapp_message {\"contact\": \"Darjeeting\", \"message\": \"how are you\"}]"},
    ]
    with patch.object(agent, "_is_neural_intent_model", return_value=True), \
         patch.object(agent, "_escalate_tool_snapshot", return_value=ModelSnapshot(provider="groq", model_name="openai/gpt-oss-120b", client=None)), \
         patch.object(agent, "_create_chat_completion", side_effect=fake_completion):
        res = asyncio.run(agent.run_step("I asked you to send a WhatsApp message, proceed with that.", history=hist))
    assert res["success"] is True
    assert captured_messages and len(captured_messages[0]) == 4  # system + 2 history turns + user query

    # VoiceSessionManager accepts repeated confirmation "Yes, yes."
    mgr = VoiceSessionManager()
    mgr._standby_mode = False
    mgr._last_wake_time = 9999999999.0
    mgr._pending_confirmation = {"tool": "send_whatsapp_message", "arguments": {"contact": "Darjeeting", "message": "Hi"}}
    mgr._pending_confirmation_at = 9999999999.0
    with patch.object(mcp_bridge, "call_tool", AsyncMock(return_value={"success": True, "message": "Sent."})) as mock_call, \
         patch.object(ws_manager, "broadcast", AsyncMock()), \
         patch.object(kokoro_tts, "speak_stream_async", AsyncMock()):
        conf_res = asyncio.run(mgr.handle_user_utterance("Yes, yes.", speak=False, source="voice"))
    assert conf_res["success"] is True
    mock_call.assert_awaited_once()
    assert mock_call.call_args.args[1]["confirmed"] is True


def test_memory_tools_store_recall_forget_and_security():
    import os
    import tempfile
    from backend.memory.store import MemoryStore
    from backend.tools import core_tools
    from backend.tools.mcp_bridge import mcp_bridge
    import backend.tools.registry  # ensure all tools are registered

    # Registered in MCP tool bridge
    for tname in ("remember_fact", "recall_memory", "forget_memory"):
        assert tname in mcp_bridge.tools

    db_file = os.path.join(tempfile.mkdtemp(prefix="friday_memtools_"), "mem.db")
    fake_vec = SimpleNamespace(add_memory=lambda *a, **kw: True, search_semantic=lambda *a, **kw: [], table=None)
    with patch("backend.memory.vector_store.vector_store", fake_vec):
        isolated_store = MemoryStore(db_path=db_file)
        isolated_store.set_preference("active_provider", "secret_internal")
        isolated_store.set_preference("api_key_backup", "sk-secret-value")
        isolated_store.log_interaction("user", "Earlier I mentioned my staging URL is staging.internal:8443")
        isolated_store.log_interaction("user", "Do you remember my staging URL?")

        with patch.object(core_tools, "memory_store", isolated_store), \
             patch.object(core_tools, "list_rules", return_value=[]):
            # 1. Remember + deduplicate
            r1 = core_tools.remember_fact("that my deploy server IP is 10.0.0.5", category="work")
            r2 = core_tools.remember_fact("my deploy server IP is 10.0.0.5", category="work")
            assert r1["success"] is True
            assert r1["fact_id"] == r2["fact_id"]
            assert "10.0.0.5" in r1["message"]

            # 2. Punctuation-safe recall + internal preference filtering + meta-recall exclusion
            rec = core_tools.recall_memory("What is my deploy server IP?")
            assert rec["success"] is True
            assert rec["count"] >= 1
            assert "10.0.0.5" in rec["message"]
            assert "active_provider" not in rec["preferences"]
            assert "api_key_backup" not in rec["preferences"]

            rec_hist = core_tools.recall_memory("staging URL")
            assert rec_hist["success"] is True
            assert any("8443" in h["content"] for h in rec_hist["history"])
            assert not any(h["content"].startswith("Do you remember") for h in rec_hist["history"])

            # 3. Forget removes stored fact
            f_res = core_tools.forget_memory("deploy server IP")
            assert f_res["success"] is True
            assert f_res["deleted"] == 1
            assert isolated_store.list_facts() == []


def test_memory_safeguards_and_agent_routing_without_dirtying_logs():
    import os
    import tempfile
    from pathlib import Path
    from backend.memory.store import MemoryStore
    from backend.tools import core_tools
    from backend.skills import skill_registry
    from backend.agent import core as core_mod

    # Skill loaded cleanly with escalate=False
    matched = skill_registry.match("what do you remember about my project", top_k=2)
    assert any(s.name == "memory_and_recall" and not s.escalate for s in matched)

    # Safeguards normalize aliases, arguments, and rescue chat_response/empty outputs
    assert apply_safeguards(
        [{"tool": "save_memory", "args": {"content": "my port is 9090"}}],
        "remember my port is 9090",
    ) == [{"tool": "remember_fact", "args": {"fact": "my port is 9090"}}]
    assert apply_safeguards(
        [{"tool": "search_memory", "args": {"topic": "deploy port"}}],
        "search memory for deploy port",
    ) == [{"tool": "recall_memory", "args": {"query": "deploy port"}}]
    assert apply_safeguards(
        [{"tool": "chat_response", "args": {"message": "Sure"}}],
        "Do you remember the command to open terminal?",
    ) == [{"tool": "recall_memory", "args": {"query": "the command to open terminal"}}]
    # Task reminders and multi-clause commands must NOT be hijacked into remember_fact
    assert apply_safeguards([], "Remember to call John at 5 PM") == []
    assert apply_safeguards([], "Remember my IP is 1.2.3.4 and open Brave") == []

    # End-to-end FridayAgentCore routing with isolated DB and temp refinement log
    db_file = os.path.join(tempfile.mkdtemp(prefix="friday_memagent_"), "mem.db")
    fake_vec = SimpleNamespace(add_memory=lambda *a, **kw: True, search_semantic=lambda *a, **kw: [], table=None)
    temp_log = Path(tempfile.mkdtemp(prefix="friday_reflog_")) / "ref.jsonl"
    agent = FridayAgentCore()

    with patch("backend.memory.vector_store.vector_store", fake_vec):
        isolated_store = MemoryStore(db_path=db_file)
        with patch.object(core_tools, "memory_store", isolated_store), \
             patch.object(core_tools, "list_rules", return_value=[]), \
             patch.object(core_mod, "memory_store", isolated_store), \
             patch("backend.memory.refinement_log.REFINEMENT_LOG_PATH", temp_log):
            res_save = asyncio.run(agent.run_step("Remember that my deploy port is 9090."))
            assert res_save["success"] is True
            assert res_save["tools_called"] == ["remember_fact"]
            assert "9090" in res_save["response"]

            res_rec = asyncio.run(agent.run_step("What do you remember about my deploy port?"))
            assert res_rec["success"] is True
            assert res_rec["tools_called"] == ["recall_memory"]
            assert "9090" in res_rec["response"]

            res_forget = asyncio.run(agent.run_step("Forget that my deploy port is 9090."))
            assert res_forget["success"] is True
            assert res_forget["tools_called"] == ["forget_memory"]
            assert isolated_store.list_facts() == []
    assert temp_log.is_file() and '"expected_tool": "remember_fact"' in temp_log.read_text(encoding="utf-8")


def test_v11_standby_action_and_compound_standby():
    from backend.agent import core as core_mod
    from backend.agent.task_controller import task_controller
    from backend.server.websocket_manager import ws_manager
    from backend.voice.kokoro_tts import kokoro_tts

    agent = FridayAgentCore()
    fake_mem_core = MagicMock()
    fake_mem_core.normalize_command_query.side_effect = lambda q: (q or "").strip().lower().rstrip(".!?")
    fake_mem_core.get_cached_command.return_value = None
    fake_mem_core.get_relevant_context.return_value = []
    fake_mem_core.get_recent_history.return_value = []

    async def fake_standby_completion(snapshot=None, **kwargs):
        msg = MagicMock()
        msg.content = '[{"tool":"standby","args":{}}]'
        msg.tool_calls = None
        choice = MagicMock()
        choice.message = msg
        resp = MagicMock()
        resp.choices = [choice]
        return resp

    with patch.object(core_mod, "memory_store", fake_mem_core), \
         patch.object(agent, "_is_neural_intent_model", return_value=True), \
         patch.object(agent, "_create_chat_completion", side_effect=fake_standby_completion):
        res_single = asyncio.run(agent.run_step("mute your mic and pause listening"))
    assert res_single["success"] is True
    assert res_single["action"] == "standby"
    assert res_single["tools_called"] == ["standby"]

    # Compound tool + trailing standby from v11-omni executes primary tool AND enters standby (and is NOT cached without standby)
    async def fake_compound_standby(snapshot=None, **kwargs):
        msg = MagicMock()
        msg.content = '[{"tool":"media_play_pause","args":{}},{"tool":"standby","args":{}}]'
        msg.tool_calls = None
        choice = MagicMock()
        choice.message = msg
        resp = MagicMock()
        resp.choices = [choice]
        return resp

    mock_exec = AsyncMock(return_value={"success": True, "executed_actions": ["media_play_pause"], "task_id": "t_sb"})
    with patch.object(core_mod, "memory_store", fake_mem_core), \
         patch.object(agent, "_is_neural_intent_model", return_value=True), \
         patch.object(agent, "_create_chat_completion", side_effect=fake_compound_standby), \
         patch.object(task_controller, "execute_task", mock_exec):
        res_comp = asyncio.run(agent.run_step("pause playback then rest"))
    assert res_comp["success"] is True
    assert res_comp["action"] == "standby"
    assert "media_play_pause" in res_comp["tools_called"] and "standby" in res_comp["tools_called"]
    fake_mem_core.save_cached_command.assert_not_called()

    # VoiceSessionManager locks standby mode when core returns action='standby'
    mgr = VoiceSessionManager()
    mgr._standby_mode = False
    mgr._last_wake_time = 9999999999.0
    fake_mem = MagicMock()
    with patch.object(FridayAgentCore, "run_step", AsyncMock(return_value={
        "success": True, "action": "standby", "response": "Going on standby.", "tools_called": ["standby"]
    })), \
         patch("backend.memory.store.memory_store", fake_mem), \
         patch.object(ws_manager, "broadcast", AsyncMock()), \
         patch.object(kokoro_tts, "speak_stream_async", AsyncMock()):
        s_res = asyncio.run(mgr.handle_user_utterance("drop to standby", speak=False, source="voice"))
    assert s_res["action"] == "standby"
    assert mgr._standby_mode is True
