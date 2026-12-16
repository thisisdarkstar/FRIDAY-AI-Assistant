"""
FRIDAY AI - Voice Session State Machine & Controller
Authoritative session state for full-duplex voice interaction.
Maintains state across microphone, continuous STT, VAD, and TTS playback.
"""

import asyncio
import logging
import os
import re
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional

logger = logging.getLogger("FRIDAY.VoiceSession")


class VoiceState(str, Enum):
    IDLE = "IDLE"
    LISTENING = "LISTENING"
    PROCESSING = "PROCESSING"
    SPEAKING = "SPEAKING"
    BARGE_IN = "BARGE_IN"


@dataclass
class VoiceSession:
    """Authoritative snapshot of active full-duplex voice session."""
    state: VoiceState = VoiceState.IDLE
    listening: bool = False
    tts_playing: bool = False
    current_tts_session_id: Optional[str] = None
    current_transcript: str = ""
    last_assistant_text: str = ""
    user_speech_detected: bool = False
    barge_in_count: int = 0
    active_task_id: Optional[str] = None
    updated_at: float = field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "state": self.state.value,
            "listening": self.listening,
            "tts_playing": self.tts_playing,
            "current_tts_session_id": self.current_tts_session_id,
            "current_transcript": self.current_transcript,
            "last_assistant_text": self.last_assistant_text[:80] if self.last_assistant_text else "",
            "user_speech_detected": self.user_speech_detected,
            "barge_in_count": self.barge_in_count,
            "active_task_id": self.active_task_id,
            "updated_at": self.updated_at,
        }


class VoiceSessionManager:
    """
    Central Coordinator for Voice Sessions.
    Emits events over the WebSocket bus to keep frontend HUD and backend in sync.
    """

    def __init__(self):
        self._session = VoiceSession()
        self._lock = asyncio.Lock()
        self._agent_turn_lock = asyncio.Lock()
        self._last_wake_time = 0.0
        # 0 = keep listening continuously after wake word until explicit standby
        self._wake_session_ttl = float(os.getenv("FRIDAY_WAKE_TTL_SECONDS", "0"))
        self._standby_mode: bool = False
        self._pending_confirmation: Optional[Dict[str, Any]] = None
        self._pending_confirmation_at: float = 0.0

    @property
    def session(self) -> VoiceSession:
        return self._session

    async def emit_event(self, event_type: str, data: Optional[Dict[str, Any]] = None) -> None:
        """Broadcast structured event to connected HUD clients."""
        try:
            from backend.server.websocket_manager import ws_manager
            payload = {
                "event": event_type,
                "session": self._session.to_dict(),
                "data": data or {},
                "timestamp": time.time(),
            }
            await ws_manager.broadcast(event_type, payload)
        except Exception as e:
            logger.debug(f"[VoiceSessionManager] WebSocket emit error ({event_type}): {e}")

    async def set_standby(self, standby: bool) -> None:
        """Synchronize standby/active-listening mode between UI and backend."""
        from backend.server.websocket_manager import ws_manager
        async with self._lock:
            self._standby_mode = bool(standby)
            if self._standby_mode:
                self._last_wake_time = 0.0
                self._pending_confirmation = None
                if not self._session.tts_playing:
                    self._session.state = VoiceState.IDLE
            else:
                self._last_wake_time = time.time()
                if not self._session.tts_playing and self._session.state != VoiceState.PROCESSING:
                    self._session.state = VoiceState.LISTENING
            self._session.updated_at = time.time()
        await ws_manager.broadcast("voice_mode", {"standby": self._standby_mode})

    async def set_listening(self, active: bool) -> None:
        async with self._lock:
            self._session.listening = active
            if active:
                if not self._session.tts_playing and self._session.state != VoiceState.PROCESSING:
                    self._session.state = VoiceState.LISTENING
            else:
                if not self._session.tts_playing and self._session.state != VoiceState.PROCESSING:
                    self._session.state = VoiceState.IDLE
            self._session.updated_at = time.time()
        await self.emit_event("voice.session.updated")

    async def on_tts_start(self, tts_session_id: str, text: str) -> None:
        """Called when TTS playback begins."""
        async with self._lock:
            self._session.tts_playing = True
            self._session.current_tts_session_id = tts_session_id
            self._session.last_assistant_text = text
            self._session.state = VoiceState.SPEAKING
            self._session.updated_at = time.time()
        await self.emit_event("tts_started", {
            "session_id": tts_session_id,
            "text": text,
        })

    async def on_tts_finished(self, tts_session_id: str) -> None:
        """Called when TTS completes cleanly without interruption."""
        async with self._lock:
            if self._session.current_tts_session_id == tts_session_id:
                self._session.tts_playing = False
                self._session.current_tts_session_id = None
                self._session.state = VoiceState.LISTENING if self._session.listening else VoiceState.IDLE
                self._session.updated_at = time.time()
                # Renew conversational dialogue window from the exact moment speech concludes (unless in standby)
                if not self._standby_mode:
                    self._last_wake_time = time.time()
        await self.emit_event("tts_finished", {"session_id": tts_session_id})

    async def on_barge_in(self, reason: str = "user_speech", cancel_task: bool = False, preserve_bookmark: bool = True) -> None:
        """Called when genuine user speech interrupts active TTS playback."""
        from backend.voice.tts_session import tts_session_manager
        cancelled_id = None
        async with self._lock:
            self._session.barge_in_count += 1
            self._session.tts_playing = False
            cancelled_id = self._session.current_tts_session_id
            self._session.current_tts_session_id = None
            self._session.state = VoiceState.BARGE_IN
            self._session.updated_at = time.time()

        # Stop audio hardware & cancel TTS session
        if not self._standby_mode:
            self._last_wake_time = time.time()
        tts_session_manager.cancel_all(reason=f"barge_in:{reason}", preserve_bookmark=preserve_bookmark)

        try:
            import sounddevice as sd
            sd.stop()
        except Exception:
            pass

        # Cancel in-flight autonomous tasks ONLY if explicitly requested (e.g. stop/cancel commands)
        if cancel_task:
            try:
                from backend.agent.task_controller import task_controller
                await task_controller.cancel_current_task(reason=f"Voice barge-in interrupted ({reason})")
            except Exception as ex:
                logger.debug(f"[VoiceSessionManager] Could not cancel task_controller on barge-in: {ex}")

        logger.info(f"[VoiceSessionManager] BARGE-IN triggered! Session '{cancelled_id}' cancelled (preserve_bookmark={preserve_bookmark}).")
        await self.emit_event("voice.barge_in", {
            "previous_tts_session_id": cancelled_id,
            "reason": reason,
            "preserve_bookmark": preserve_bookmark,
        })
        await self.emit_event("tts_cancelled", {
            "session_id": cancelled_id,
            "reason": reason,
        })

        # Immediately transition back to LISTENING
        async with self._lock:
            self._session.state = VoiceState.LISTENING if self._session.listening else VoiceState.IDLE
            self._session.updated_at = time.time()
        await self.emit_event("voice.session.updated")

    async def on_agent_processing_start(self, query: str) -> None:
        async with self._lock:
            self._session.state = VoiceState.PROCESSING
            self._session.current_transcript = query
            self._session.updated_at = time.time()
        await self.emit_event("agent_processing", {"query": query})

    async def on_agent_processing_complete(self, response: str, tools_called: Optional[List[str]] = None) -> None:
        async with self._lock:
            self._session.last_assistant_text = response
            self._session.updated_at = time.time()
        await self.emit_event("agent_completed", {
            "response": response,
            "tools_called": tools_called or [],
        })

    @staticmethod
    def _match_wake_phrase(clean_lower: str) -> tuple[Optional[str], bool]:
        """Match leading or trailing wake phrase ('hey friday', ..., 'friday')."""
        wake_prefixes = ("hey friday", "hi friday", "ok friday", "okay friday", "friday")
        for p in wake_prefixes:
            if clean_lower == p or clean_lower.startswith(p + " ") or clean_lower.startswith(p + ","):
                return p, False
        for p in wake_prefixes:
            if clean_lower.endswith(" " + p) or clean_lower.endswith("," + p) or clean_lower.endswith(", " + p):
                return p, True
        return None, False

    async def handle_user_utterance(
        self,
        text: str,
        speak: bool = True,
        source: str = "voice",
        session_id: str = "voice",
    ) -> Dict[str, Any]:
        """
        Unified Authoritative Voice Pipeline Handler (Phase 3 Item 3.6).
        Coordinates stop phrases, task cancel, acoustic echo suppression,
        barge-in, agent execution, telemetry broadcast, persistent memory logging,
        and streaming speech synthesis across both HTTP and CLI voice entrypoints.
        """
        clean_text = (text or "").strip()
        if not clean_text:
            return {"success": False, "error": "Empty voice text", "action": "ignored"}

        from backend.voice.kokoro_tts import kokoro_tts
        from backend.voice.echo_filter import echo_filter
        from backend.voice.tts_session import tts_session_manager
        from backend.memory.store import memory_store
        from backend.server.websocket_manager import ws_manager
        from backend.agent.core import friday_agent
        from backend.agent.task_queue import task_queue_manager

        clean_lower = clean_text.lower().rstrip(".!?,")

        # 0.1 Acoustic Feedback & Speaker Echo Suppression (must run before hard-stop / confirmation gates
        # so echoed TTS prompts ending in "cancel" or "stop" never self-cancel pending actions)
        if len(clean_lower.split()) > 2 and echo_filter.is_echo(clean_text):
            logger.info(f"[VoiceSession] Acoustic feedback suppressed: '{clean_text}' matches recent assistant speech.")
            await self.emit_event("voice_echo_detected", {"text": clean_text})
            return {
                "success": True,
                "action": "echo_suppressed",
                "message": "Acoustic feedback suppressed.",
                "query": clean_text
            }

        # 0.25 STANDBY LOCK: When in standby, ignore everything until explicit "Friday" wake keyword
        if self._standby_mode and source in ("voice", "cli_voice", "websocket_voice"):
            _woke_prefix, _ = self._match_wake_phrase(clean_lower)
            if not _woke_prefix:
                logger.info(f"[VoiceSession] Standby active — ignored '{clean_text}' (waiting for 'Friday' wake word).")
                return {
                    "success": False,
                    "action": "ignored_no_wake_word",
                    "message": "Standing by: say 'Friday' to wake.",
                    "response": "",
                }
            self._standby_mode = False
            logger.info(f"[VoiceSession] Woke up from standby via '{clean_text}'.")
            await ws_manager.broadcast("voice_mode", {"standby": False})

        # 0.5 VOICE CONFIRMATION Gate (Handles "yes" / "yes, yes" / "no" or explicit repeat when a destructive action is awaiting approval)
        if self._pending_confirmation and (time.time() - self._pending_confirmation_at) <= 45.0:
            yes_set = {"yes", "yeah", "yep", "confirm", "proceed", "go ahead", "do it", "yes please", "ok", "okay", "sure", "confirm it", "proceed with it"}
            no_set = {"no", "nope", "cancel", "don't", "do not", "abort", "never mind", "nevermind"}
            confirm_norm = re.sub(r"[^\w'\s]", " ", clean_lower)
            confirm_norm = re.sub(r"\s+", " ", confirm_norm).strip()
            confirm_norm = re.sub(r"^(yes|yeah|yep|yup|no|nope)(?:\s+\1)+$", r"\1", confirm_norm)
            pending = self._pending_confirmation
            p_tool = pending.get("tool", "")
            _explicit_repeat_confirm = (
                p_tool == "close_app"
                and bool(re.search(r"\bclose\b.*\b(chrome|edge|msedge|brave|firefox|browser)\b", clean_lower))
            )
            if confirm_norm in yes_set or _explicit_repeat_confirm:
                self._pending_confirmation = None
                tool_name = p_tool
                tool_args = dict(pending.get("arguments") or {})
                tool_args["confirmed"] = True
                logger.info(f"[VoiceSession] Voice confirmation APPROVED for '{tool_name}'.")
                from backend.tools.mcp_bridge import mcp_bridge
                c_res = await mcp_bridge.call_tool(tool_name, tool_args)
                ack = (c_res.get("message") or ("Done." if c_res.get("success") else c_res.get("error") or "Action failed.")) if isinstance(c_res, dict) else "Done."
                try:
                    memory_store.log_interaction(role="user", content=clean_text, session_id=session_id)
                    memory_store.log_interaction(role="assistant", content=ack, session_id=session_id)
                except Exception:
                    pass
                if isinstance(c_res, dict) and c_res.get("success"):
                    friday_agent._last_executed_action = {"tool": tool_name, "args": tool_args}
                    friday_agent._last_pending_action = None
                await ws_manager.broadcast("agent_response", {"text": ack, "tools_called": [tool_name], "source": source})
                if speak and ack:
                    asyncio.create_task(kokoro_tts.speak_stream_async(ack))
                await ws_manager.broadcast("status", {"state": "idle"})
                return {"success": bool(isinstance(c_res, dict) and c_res.get("success", True)), "response": ack, "tools_called": [tool_name]}
            if confirm_norm in no_set:
                self._pending_confirmation = None
                friday_agent._last_pending_action = None
                ack = "Okay, cancelled."
                try:
                    memory_store.log_interaction(role="user", content=clean_text, session_id=session_id)
                    memory_store.log_interaction(role="assistant", content=ack, session_id=session_id)
                except Exception:
                    pass
                await ws_manager.broadcast("agent_response", {"text": ack, "source": source})
                if speak:
                    asyncio.create_task(kokoro_tts.speak_stream_async(ack))
                await ws_manager.broadcast("status", {"state": "idle"})
                return {"success": True, "action": "confirmation_cancelled", "response": ack}
        elif self._pending_confirmation:
            self._pending_confirmation = None

        # 1. HARD STOP Detection (Immediately halts speech, cancels active task, and purges queue)
        hard_stop_phrases = {
            "stop", "friday stop", "hey friday stop", "hi friday stop",
            "shut up", "be quiet", "cancel", "halt", "stop speaking",
            "stop reading", "quiet", "silence", "stop it", "never mind",
            "nevermind", "forget it", "dismiss", "abort", "terminate",
            "that's enough", "thats enough", "that is enough", "enough",
            "okay that's enough", "ok that's enough", "okay stop", "ok stop",
            "stop talking", "please stop", "alright that's enough", "that will do",
            "that'll do", "shut down", "hush", "shh", "cut it out", "stop it friday"
        }
        task_cancel_phrases = {
            "stop task", "cancel task", "stop the task", "cancel the task", "cancel that"
        }

        # Domain commands like "cancel the timer", "cancel all reminders", or "stop the alarm"
        # must reach the agent instead of being swallowed as a TTS barge-in hard stop.
        _has_action_object = bool(re.search(
            r"\b(timer|timers|alarm|alarms|reminder|reminders|recording|music|media|video|song|playback|download)\b",
            clean_lower,
        ))
        is_hard_stop = (
            clean_lower in hard_stop_phrases
            or clean_lower in task_cancel_phrases
            or (
                not _has_action_object
                and (
                    any(clean_lower.endswith(f" {s}") for s in [
                        "stop", "shut up", "be quiet", "silence", "cancel", "never mind",
                        "forget it", "that's enough", "thats enough", "that is enough",
                        "enough", "stop talking", "cut it out", "that'll do"
                    ])
                    or any(clean_lower.startswith(f"{s} ") for s in [
                        "stop", "shut up", "be quiet", "cancel", "that's enough",
                        "thats enough", "that is enough", "enough", "stop talking"
                    ])
                )
            )
            or bool(re.search(r"\b(that'?s enough|that is enough|stop talking|be quiet|shut up)\b", clean_lower))
        )

        if is_hard_stop:
            logger.info(f"[VoiceSession] Hard stop triggered: '{clean_text}'. Halting audio, purging queue, and cancelling tasks.")
            task_queue_manager.clear()
            tts_session_manager.clear_bookmark()
            kokoro_tts.interrupt(preserve_bookmark=False)
            await self.on_barge_in(reason="hard_stop", cancel_task=True, preserve_bookmark=False)
            await ws_manager.broadcast("status", {"state": "idle"})
            return {"success": True, "action": "hard_stop", "message": "Stopped, queue cleared, and tasks cancelled."}

        # 1.25 STANDBY / SLEEP ASSISTANT Detection (Ends active dialogue; excludes PC power sleep)
        _pc_power_nouns = ("computer", "pc", "laptop", "system", "windows", "machine", "desktop")
        _mentions_pc = any(w in clean_lower.split() for w in _pc_power_nouns)
        _standby_re = re.compile(
            r"^(?:(?:hey|ok|okay|hi|alright|great|good|fine|nothing|well|so)(?:[\s,]+)?(?:friday[\s,]+)?|(?:friday[\s,]+))*"
            r"(?:please\s+|just\s+|now\s+)*"
            r"(?:go\s+to\s+stand\s*by(?:\s+mode)?|stand\s*by(?:\s+mode|\s+for\s+now)?|"
            r"go\s+to\s+sleep|sleep\s+(?:mode|now|for\s+now)|that'?s\s+all(?:\s+for\s+now)?)"
            r"(?:[\s,]+friday)?$"
        )
        if not _mentions_pc and _standby_re.match(clean_lower):
            from backend.memory.refinement_log import record_refinement_case
            record_refinement_case(clean_text, "fast_path_rescue", expected_tool="standby")
            logger.info(f"[VoiceSession] Standby triggered: '{clean_text}'. Ending active dialogue.")
            task_queue_manager.clear()
            tts_session_manager.clear_bookmark()
            kokoro_tts.interrupt(preserve_bookmark=False)
            await self.on_barge_in(reason="standby", cancel_task=True, preserve_bookmark=False)
            self._standby_mode = True
            self._last_wake_time = 0.0
            self._pending_confirmation = None
            ack = "Standing by, Boss."
            await ws_manager.broadcast("voice_mode", {"standby": True})
            await ws_manager.broadcast("agent_response", {"text": ack, "source": source})
            if speak:
                asyncio.create_task(kokoro_tts.speak_stream_async(ack))
            await ws_manager.broadcast("status", {"state": "idle"})
            return {"success": True, "action": "standby", "response": ack}

        # 1.5 PAUSE / HOLD ON Detection (Only when TTS is actively speaking AND not a media command)
        _media_nouns = (
            "video", "music", "song", "track", "youtube", "spotify",
            "movie", "media", "player", "netflix", "vlc", "audio", "it",
        )
        _mentions_media = any(w in clean_lower.split() for w in _media_nouns)
        _tts_speaking = bool(kokoro_tts.is_speaking or getattr(tts_session_manager, "active_session", None))

        pause_phrases = {
            "pause", "friday pause", "hey friday pause", "hi friday pause",
            "hold on", "hold on friday", "wait a second", "wait a minute",
            "hold up", "pause speaking", "pause reading"
        }
        is_pause = (
            _tts_speaking
            and not _mentions_media
            and (
                clean_lower in pause_phrases
                or any(clean_lower.startswith(f"{p} ") for p in ["hold on", "wait a second"])
            )
        )
        if is_pause:
            logger.info(f"[VoiceSession] Pause triggered: '{clean_text}'. Bookmarking remaining speech.")
            tts_session_manager.create_bookmark(reason="user_pause")
            kokoro_tts.interrupt(preserve_bookmark=True)
            await self.on_barge_in(reason="user_pause", cancel_task=False, preserve_bookmark=True)
            ack = "Paused. Say 'continue' whenever you are ready, Boss."
            await ws_manager.broadcast("agent_response", {"text": ack, "source": source})
            if speak:
                asyncio.create_task(kokoro_tts.speak_stream_async(ack))
            await ws_manager.broadcast("status", {"state": "paused"})
            return {"success": True, "action": "speech_paused", "response": ack}

        # 1.6 RESUME / CONTINUE Detection (Only when a TTS speech bookmark exists and not a media command)
        resume_phrases = {
            "continue", "resume", "go ahead", "keep going", "read on",
            "continue reading", "unpause", "friday continue", "friday resume",
            "carry on", "keep reading", "play on"
        }
        _existing_bm = tts_session_manager.get_bookmark()
        if clean_lower in resume_phrases and not _mentions_media and _existing_bm and _existing_bm.remaining_text:
            logger.info(f"[VoiceSession] Resume triggered: '{clean_text}'.")
            remaining_text = _existing_bm.remaining_text
            tts_session_manager.clear_bookmark()
            logger.info(f"[VoiceSession] Resuming speech bookmark: '{remaining_text[:60]}...'")
            await ws_manager.broadcast("agent_response", {"text": f"[Resuming] {remaining_text}", "source": source})
            if speak:
                asyncio.create_task(kokoro_tts.speak_stream_async(remaining_text))
            await ws_manager.broadcast("status", {"state": "speaking"})
            return {"success": True, "action": "speech_resumed", "response": remaining_text}

        # 1.7 REPEAT / CLARIFICATION Detection
        repeat_phrases = {
            "repeat that", "what did you say", "say that again", "repeat last",
            "repeat", "pardon", "could you repeat that", "can you repeat that"
        }
        if clean_lower in repeat_phrases:
            last_text = self._session.last_assistant_text
            if last_text:
                repeat_text = f"I said: {last_text}"
                await ws_manager.broadcast("agent_response", {"text": repeat_text, "source": source})
                if speak:
                    asyncio.create_task(kokoro_tts.speak_stream_async(repeat_text))
                return {"success": True, "action": "repeated", "response": repeat_text}

        # 1.8 DYNAMIC QUEUE COMMAND ("Also do X", "Queue Y", "Then do Z")
        queue_prefixes = ("also ", "and also ", "queue ", "add to queue ", "then ")
        matched_queue_prefix = None
        for qp in queue_prefixes:
            if clean_lower.startswith(qp):
                matched_queue_prefix = qp
                break

        if matched_queue_prefix:
            sub_cmd = clean_text[len(matched_queue_prefix):].lstrip(" ,:!-").strip()
            if sub_cmd:
                item = task_queue_manager.enqueue(sub_cmd, source=source, session_id=session_id)
                ack = f"Added '{sub_cmd}' to the task queue."
                logger.info(f"[VoiceSession] Explicitly queued: '{sub_cmd}'")
                await ws_manager.broadcast("agent_response", {"text": ack, "source": source})
                if speak and not tts_session_manager.is_speaking():
                    asyncio.create_task(kokoro_tts.speak_stream_async(ack))
                return {"success": True, "action": "command_queued", "queued_command": sub_cmd, "response": ack}

        # 2. Acoustic Feedback & Speaker Echo Suppression (1-2 word residual echo check)
        if len(clean_lower.split()) <= 2 and echo_filter.is_echo(clean_text):
            logger.info(f"[VoiceSession] Acoustic feedback suppressed: '{clean_text}' matches recent assistant speech.")
            await self.emit_event("voice_echo_detected", {"text": clean_text})
            return {
                "success": True,
                "action": "echo_suppressed",
                "message": "Acoustic feedback suppressed.",
                "query": clean_text
            }

        # 3. Wake Word & Active Dialogue Verification
        clean_lower = clean_text.lower()
        matched_prefix, matched_trailing = self._match_wake_phrase(clean_lower)

        now = time.time()
        require_wake = os.getenv("FRIDAY_REQUIRE_WAKE_WORD", "true").strip().lower() in ("1", "true", "yes", "on")
        is_active_dialogue = (
            not self._standby_mode
            and self._last_wake_time > 0.0
            and (self._wake_session_ttl <= 0 or (now - self._last_wake_time) < self._wake_session_ttl)
        )

        if not matched_prefix and require_wake and source in ("voice", "cli_voice", "websocket_voice") and not is_active_dialogue:
            logger.info(f"[VoiceSession] Voice utterance '{clean_text}' ignored: Wake word ('Hey Friday') not detected and not in active dialogue.")
            return {
                "success": False,
                "action": "ignored_no_wake_word",
                "message": "Ignored: wake word ('Hey Friday') required to activate.",
                "response": ""
            }

        # 3.2 Authorized Barge-In if assistant was speaking (Halt audio immediately for verified user turn)
        if tts_session_manager.is_speaking():
            logger.info(f"[VoiceSession] Authorized user barged in during speech with: '{clean_text}'. Stopping active audio.")
            await self.on_barge_in(reason="user_utterance", cancel_task=False, preserve_bookmark=True)

        # 3.5 Process Wake Word acknowledgement or command extraction
        if matched_prefix:
            self._last_wake_time = now
            await ws_manager.broadcast("wake_detected", {"wake_word": matched_prefix})
            if matched_trailing:
                stripped = re.sub(rf"[\s,]+{re.escape(matched_prefix)}[.!?]*$", "", clean_text, flags=re.IGNORECASE).strip(" ,:!-")
                # Keep full text if stripping leaves only a bare verb targeting FRIDAY (e.g. "Close Friday")
                if stripped.lower() in ("close", "minimize", "maximize", "hide", "show", "quit", "exit", "restart"):
                    stripped = clean_text
            else:
                stripped = clean_text[len(matched_prefix):].lstrip(" ,:!-").strip()
            if not stripped:
                user_name = memory_store.get_preference("user_name", "Boss")
                ack = f"Yes, {user_name}?"
                await self.on_agent_processing_start(clean_text)
                await self.on_agent_processing_complete(ack, [])
                await ws_manager.broadcast("agent_response", {"text": ack, "source": source})
                if speak:
                    asyncio.create_task(kokoro_tts.speak_stream_async(ack))
                await ws_manager.broadcast("status", {"state": "listening"})
                return {"success": True, "action": "wake_acknowledged", "response": ack}
            clean_text = stripped
        else:
            self._last_wake_time = now

        # 3.8 Multi-Intent / Chained Command Parsing in Single Utterance ("X and then Y")
        chain_delimiters = [
            r'\s+and\s+then\s+',
            r',\s*then\s+',
            r'\s+and\s+after\s+that\s+',
            r',\s*after\s+that\s+',
            r'\s+and\s+also\s+',
        ]
        chain_regex = "|".join(chain_delimiters)
        split_commands = [c.strip() for c in re.split(chain_regex, clean_text, flags=re.IGNORECASE) if c.strip()]
        if len(split_commands) > 1:
            clean_text = split_commands[0]
            for subsequent in split_commands[1:]:
                task_queue_manager.enqueue(subsequent, source=source, session_id=session_id)
            logger.info(f"[VoiceSession] Chained command split: primary='{clean_text}', queued={split_commands[1:]}")

        # Strip trailing standby suffix (e.g., "Close the current tab and standby") so primary
        # command executes cleanly and FRIDAY enters standby right after.
        _standby_after = False
        if not _mentions_pc:
            _trail_sb = re.search(
                r"(?:\s*,\s*|\s+(?:and|then)\s+)(?:please\s+)?"
                r"(?:go\s+to\s+stand\s*by(?:\s+mode)?|stand\s*by(?:\s+mode|\s+for\s+now)?|that'?s\s+all(?:\s+for\s+now)?)[.!?]*$",
                clean_text,
                flags=re.IGNORECASE,
            )
            if _trail_sb and _trail_sb.start() > 0:
                clean_text = clean_text[:_trail_sb.start()].strip(" ,.!?")
                _standby_after = True

        # Retain recent speech bookmark (< 60s) from barge-in so user can say 'continue'
        # after a quick command; expire older bookmarks.
        existing_bm = tts_session_manager.get_bookmark()
        if existing_bm:
            bm_age = time.time() - getattr(existing_bm, "interrupted_at", 0)
            if bm_age > 60:
                tts_session_manager.clear_bookmark()

        # 4. Execute via Agent with Immediate Standby Lock & Serialized Turn Execution
        if _standby_after:
            # Lock standby immediately so slow commands ending with "and standby" cannot
            # accept overlapping follow-ups or noise before run_step completes.
            self._standby_mode = True
            self._last_wake_time = 0.0
            await ws_manager.broadcast("voice_mode", {"standby": True})
            logger.info("[VoiceSession] Trailing standby activated after primary command.")

        async with self._agent_turn_lock:
            await self.on_agent_processing_start(clean_text)
            await ws_manager.broadcast("status", {"state": "thinking"})
            await ws_manager.broadcast("user_query", {"query": clean_text, "source": source})

            try:
                memory_store.log_interaction(role="user", content=clean_text, session_id=session_id)
            except Exception as e:
                logger.warning(f"[VoiceSession] Failed to log user query to memory: {e}")

            res = await friday_agent.run_step(clean_text, session_id=session_id)
            if res.get("requires_confirmation") and res.get("pending_confirmation"):
                self._pending_confirmation = res["pending_confirmation"]
                self._pending_confirmation_at = time.time()
                if _standby_after:
                    # Keep dialogue active temporarily so user can answer "yes" / "no"
                    self._standby_mode = False
                    self._last_wake_time = time.time()
                    await ws_manager.broadcast("voice_mode", {"standby": False})
            ans = res.get("response", "")
            tools_called = res.get("tools_called", [])

            should_standby = bool(_standby_after or res.get("action") == "standby")
            if should_standby and not res.get("requires_confirmation"):
                if ans and "stand" not in ans.lower():
                    ans = f"{ans.rstrip('.!?')}. Standing by."
                elif not ans:
                    ans = "Standing by, Boss."
                self._standby_mode = True
                self._last_wake_time = 0.0
                if not _standby_after:
                    await ws_manager.broadcast("voice_mode", {"standby": True})

            # Register assistant speech into echo filter immediately BEFORE playback begins
            if ans:
                echo_filter.record_speech(ans)

            try:
                mem_ans = ans
                if res.get("requires_confirmation") and res.get("pending_confirmation"):
                    import json as _json
                    pc = res["pending_confirmation"]
                    mem_ans = f"{ans} [Pending action: {pc.get('tool')} {_json.dumps(pc.get('arguments') or {})}]"
                memory_store.log_interaction(role="assistant", content=mem_ans, session_id=session_id)
            except Exception as e:
                logger.warning(f"[VoiceSession] Failed to log assistant response to memory: {e}")

            await self.on_agent_processing_complete(ans, tools_called)

            await ws_manager.broadcast("agent_response", {
                "text": ans,
                "tools_called": tools_called,
                "source": source
            })

            if speak and ans:
                asyncio.create_task(kokoro_tts.speak_stream_async(ans))

            if not should_standby or res.get("requires_confirmation"):
                self._last_wake_time = time.time()
            await ws_manager.broadcast("status", {"state": "idle"})

            # Check and trigger execution of any remaining queued tasks
            if not task_queue_manager.is_empty():
                asyncio.create_task(self._process_next_queued_command(speak=speak, source=source, session_id=session_id))

            return {
                "success": res.get("success", True),
                "query": clean_text,
                "response": ans,
                "tools_called": tools_called,
                "action": "standby" if should_standby else "completed",
                "terminal_verified": res.get("terminal_verified", False),
            }

    async def _process_next_queued_command(
        self, speak: bool = True, source: str = "voice", session_id: str = "voice"
    ) -> None:
        """Pulls and executes the next command from the TaskQueue once previous turn completes."""
        from backend.agent.task_queue import task_queue_manager
        if task_queue_manager.is_processing or task_queue_manager.is_empty():
            return

        task_queue_manager.is_processing = True
        try:
            # Brief natural pause between queued tasks so user can perceive transition
            await asyncio.sleep(1.0)
            next_cmd = task_queue_manager.dequeue()
            if next_cmd:
                logger.info(f"[VoiceSession] Executing queued command: '{next_cmd.command}'")
                await self.handle_user_utterance(
                    next_cmd.command,
                    speak=speak,
                    source=next_cmd.source or source,
                    session_id=next_cmd.session_id or session_id
                )
        except Exception as e:
            logger.error(f"[VoiceSession] Error processing queued command: {e}")
        finally:
            task_queue_manager.is_processing = False
            if not task_queue_manager.is_empty():
                asyncio.create_task(
                    self._process_next_queued_command(speak=speak, source=source, session_id=session_id)
                )


def recover_audio_devices() -> bool:
    """
    Re-initialize PortAudio after audio device change, disconnection, or failure (Phase 3 Item 3.5).
    Refreshes PortAudio host API and device enumerations on both server and CLI paths.
    """
    try:
        import sounddevice as sd
        try:
            sd._terminate()
        except Exception:
            pass
        sd._initialize()
        logger.info("[AudioRecovery] Successfully re-initialized sounddevice audio host API.")
        return True
    except Exception as e:
        logger.warning(f"[AudioRecovery] Failed to re-initialize sounddevice: {e}")
        return False


# Global Singleton
voice_session_manager = VoiceSessionManager()

