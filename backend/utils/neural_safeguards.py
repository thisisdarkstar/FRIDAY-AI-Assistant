"""Production Safeguard & Normalization Engine for FRIDAY AI.

Provides deterministic, sub-millisecond (<1ms) post-processing, alias resolution,
action-precedence arbitration, and graceful model cascading:
1. Tool Name Aliases & Synonyms
2. Application Name Normalization
3. Action-Over-Chitchat Precedence Guardrail
4. Argument Coercion & Clamping
5. Automatic 1.5B Cascade for complex compound clauses
"""

from __future__ import annotations

import json
import logging
import os
import re
import time
from typing import Any, Dict, List, Optional, Tuple
import requests

logger = logging.getLogger(__name__)

OLLAMA_ENDPOINT = os.getenv("OLLAMA_API_BASE", "http://127.0.0.1:11434") + "/api/generate"
DEFAULT_PRIMARY_MODEL = os.getenv("ROUTER_MODEL", "friday:latest")
DEFAULT_FALLBACK_MODEL: Optional[str] = None  # 1.5B eliminated to reserve VRAM for friday-vision:latest

# =============================================================================
# 1. CANONICAL MAPS & SYNONYMS (Safeguards 1 & 2)
# =============================================================================

TOOL_CANONICAL_MAP = {
    # Synonyms / Hallucinated variants -> Canonical FRIDAY MCP tool
    "check_system_info": "get_system_info",
    "system_info": "get_system_info",
    "get_version": "chat_response",
    "check_system": "get_system_info",
    "system_status": "get_system_info",
    "file_delete": "delete_file",
    "remove_file": "delete_file",
    "organize_directory": "organize_directory_by_type",
    "organize_files": "organize_directory_by_type",
    "organize_directory_by_type": "organize_directory_by_type",
    "change_volume": "change_volume",
    "adjust_volume": "change_volume",
    "decrease_volume": "change_volume",
    "increase_volume": "change_volume",
    "volume_set": "set_volume",
    "brightness_set": "set_brightness",
    "adjust_brightness": "set_brightness",
    "decrease_brightness": "set_brightness",
    "increase_brightness": "set_brightness",
    "dim_brightness": "set_brightness",
    "get_brightness": "get_brightness",
    "brightness_status": "get_brightness",
    "current_brightness": "get_brightness",
    "mute_audio": "mute_volume",
    "mute_sound": "mute_volume",
    "unmute_audio": "unmute_volume",
    "unmute_sound": "unmute_volume",
    "toggle_audio": "toggle_mute",
    "pop_window": "press_key",
    "dismiss_popup": "press_key",
    "call_app": "set_reminder",
    "speak": "chat_response",
    "assistant_reply": "chat_response",
    "conversation": "chat_response",
    "chat_message_send": "send_whatsapp_message",
    "whatsapp_send": "send_whatsapp_message",
    "telegram_send": "send_telegram_message",
    "capture_screen": "take_screenshot",
    "screenshot": "take_screenshot",
    "write_text": "type_text",
    "insert_text": "type_text",
    "input_text": "type_text",
    "open_app": "launch_app",
    "launch_application": "launch_app",
    "start_app": "launch_app",
    "restore_app": "restore_window",
    "minimize_app": "minimize_window",
    "maximize_app": "maximize_window",
    "focus_app": "focus_window",
    "get_time": "get_current_time",
    "time": "get_current_time",
    "current_time": "get_current_time",
    "get_date": "get_current_time",
    "date": "get_current_time",
    "get_volume": "get_volume_status",
    "volume_status": "get_volume_status",
    "check_volume": "get_volume_status",
    "theme": "get_system_theme",
    "theme_status": "get_system_theme",
    "system_theme": "get_system_theme",
    "toggle_dark_mode": "set_system_theme",
    "dark_mode": "set_system_theme",
    "monitors_info": "get_monitors_info",
    "get_monitors": "get_monitors_info",
    "list_monitors": "get_monitors_info",
    "list_screens": "get_monitors_info",
    "list_towers": "get_monitors_info",
    # Scheduler, Timers & Alarms
    "create_timer": "set_timer",
    "timer_stop": "pause_timer",
    "pause_timer": "pause_timer",
    "resume_timer": "resume_timer",
    "reset_timer": "resume_timer",
    "create_reminder": "set_reminder",
    "add_reminder": "set_reminder",
    "reminder_set": "set_reminder",
    "create_alarm": "set_alarm",
    "add_alarm": "set_alarm",
    "alarm_set": "set_alarm",
    # Media & Playback Controls
    "play_previous_track": "media_prev_track",
    "previous_track": "media_prev_track",
    "prev_track": "media_prev_track",
    "play_next_track": "media_next_track",
    "next_track": "media_next_track",
    "pause_music": "media_play_pause",
    "pause_playback": "media_play_pause",
    "resume_music": "media_play_pause",
    "resume_playback": "media_play_pause",
    "stop_music": "media_stop",
    "stop_playback": "media_stop",
    # Multi-Monitor Screenshots
    "capture_monitor_screenshot": "capture_monitor_screenshot",
    "monitor_screenshot": "capture_monitor_screenshot",
    # Long-Term Memory & Recall
    "save_memory": "remember_fact",
    "store_memory": "remember_fact",
    "save_fact": "remember_fact",
    "store_fact": "remember_fact",
    "add_memory": "remember_fact",
    "add_fact": "remember_fact",
    "remember": "remember_fact",
    "search_memory": "recall_memory",
    "search_memories": "recall_memory",
    "get_memory": "recall_memory",
    "query_memory": "recall_memory",
    "retrieve_memory": "recall_memory",
    "recall": "recall_memory",
    "memory_search": "recall_memory",
    "delete_memory": "forget_memory",
    "forget_fact": "forget_memory",
    "remove_memory": "forget_memory",
    "forget": "forget_memory",
}

APP_CANONICAL_MAP = {
    "google": "chrome",
    "google chrome": "chrome",
    "browser": "chrome",
    "internet": "chrome",
    "ms word": "winword",
    "word": "winword",
    "word document": "winword",
    "excel": "excel",
    "ms excel": "excel",
    "powerpoint": "powerpnt",
    "vscode": "code",
    "vs code": "code",
    "visual studio code": "code",
    "spotify music": "spotify",
    "whatsapp web": "whatsapp",
    "slack desktop": "slack",
    "discord app": "discord",
    "calculator app": "calc",
    "calculator": "calc",
    "notepad app": "notepad",
    "task manager": "task manager",
    "task manager app": "task manager",
    "windows settings": "settings",
    "antigravity ide": "antigravity",
    "antigravityide": "antigravity",
}

# Strong action trigger patterns that should NEVER be swallowed by a greeting
ACTION_PATTERNS = [
    (r"\b(?:set|turn|change|put)\s+volume\s+(?:to\s+)?(\d+)", "set_volume", lambda m: {"level": int(m.group(1))}),
    (r"\bunmute\s+(?:audio|sound|volume|system)\b", "unmute_volume", lambda m: {}),
    (r"\bmute\s+(?:audio|sound|volume|system)\b", "mute_volume", lambda m: {}),
    (r"\b(?:set|turn|change)\s+brightness\s+(?:to\s+)?(\d+)", "set_brightness", lambda m: {"level": int(m.group(1))}),
    (r"\b(?:what(?:\'s|\s+is)?\s+(?:the\s+)?brightness|check\s+brightness)\b", "get_brightness", lambda m: {}),
    (r"\b(?:take|grab|capture)\s+(?:a\s+)?screenshot", "take_screenshot", lambda m: {}),
    (r"\b(?:open|launch|start)\s+([a-zA-Z0-9_\s]+)", "launch_app", lambda m: {"name": m.group(1).strip()}),
    (r"\b(?:close|quit|kill|exit)\s+([a-zA-Z0-9_\s]+)", "close_app", lambda m: {"name": m.group(1).strip()}),
    (r"\b(?:what(?:\'s|\s+is)?\s+(?:the\s+)?time|what\s+time\s+is\s+it|current\s+time)\b", "get_current_time", lambda m: {}),
    (r"\b(?:what(?:\'s|\s+is)?\s+(?:the\s+)?date|what\s+date\s+is\s+it|today(?:\'s)?\s+date)\b", "get_current_time", lambda m: {}),
    (r"^\s*(?:type|write|insert)\s+(?:text\s+)?['\"]?(.+?)['\"]?\s*$", "type_text", lambda m: {"text": m.group(1).strip("'\"")}),
    (r"\bpress\s+(?:the\s+)?([a-zA-Z0-9_\-]+)\s+key\b", "press_key", lambda m: {"key": m.group(1).strip().lower()}),
    (r"\b(?:lock\s+(?:the\s+)?(?:screen|pc|workstation|computer))\b", "lock_workstation", lambda m: {}),
]


def normalize_memory_tool_args(tool_name: str, raw_args: Dict[str, Any]) -> Dict[str, Any]:
    """Normalize memory-tool argument aliases into exact MCP parameter names."""
    args = raw_args if isinstance(raw_args, dict) else {}
    if tool_name == "remember_fact":
        fact_val = args.get("fact") or args.get("content") or args.get("text") or args.get("memory") or args.get("value") or ""
        out: Dict[str, Any] = {"fact": str(fact_val).strip()} if fact_val else {}
        if args.get("category"):
            out["category"] = str(args["category"]).strip()
        return out
    if tool_name == "recall_memory":
        q_val = args.get("query") or args.get("topic") or args.get("q") or args.get("keyword") or args.get("subject") or ""
        out = {"query": str(q_val).strip()}
        if args.get("limit") is not None:
            try:
                out["limit"] = int(args["limit"])
            except Exception:
                pass
        return out
    if tool_name == "forget_memory":
        f_val = args.get("query") or args.get("fact") or args.get("topic") or args.get("text") or args.get("memory") or ""
        return {"query": str(f_val).strip()} if f_val else {}
    return args


def extract_explicit_memory_action(user_query: str) -> Optional[Dict[str, Any]]:
    """Extract deterministic remember_fact / recall_memory / forget_memory calls from explicit user phrasing."""
    raw = (user_query or "").strip()
    if not raw:
        return None
    # Do not hijack multi-action compound utterances ("remember my IP and open brave")
    if re.search(
        r"\b(?:and\s+(?:then|open|launch|close|play|search|send|write|create|take|set)|then)\b",
        raw,
        re.IGNORECASE,
    ):
        return None

    q = re.sub(
        r"^(?:(?:okay|ok|alright|hey|hi|friday|please|now|so|well|um|uh|can\s+you|could\s+you)[\s,]+)+",
        "",
        raw,
        flags=re.IGNORECASE,
    ).strip()
    q_low = q.lower()

    # 1. Explicit forget ("forget that...", "forget my...", "delete memory about...")
    forget_patterns = (
        r"^(?:forget|erase|delete|remove|clear)\s+(?:the\s+)?(?:fact|memory|memories)\s+(?:about|of|matching|that)\s+(.+)$",
        r"^forget\s+(?:what\s+i\s+(?:said|told\s+you)\s+about\s+|that\s+)?(.+)$",
    )
    for pat in forget_patterns:
        m = re.match(pat, q, re.IGNORECASE)
        if m:
            target = m.group(1).strip(" .!?\"'")
            if target and target.lower() not in ("it", "that", "this", "everything"):
                return {"tool": "forget_memory", "args": {"query": target}}

    # 2. Explicit remember fact ("remember that...", "remember my...", "save to memory that...")
    # Never catch task reminders ("remember to call mom") or behavioral rules ("remember always to...")
    if not re.match(r"^(?:don'?t\s+forget|remember)\s+to\b", q_low):
        remember_patterns = (
            r"^(?:remember|note\s+down|keep\s+in\s+mind|don'?t\s+forget)\s+(?:that\s+)?(.+)$",
            r"^(?:save|store|add)\s+(?:this\s+)?(?:to|in)\s+(?:your\s+|my\s+)?memory(?:\s+that)?\s*:?\s*(.+)$",
        )
        for pat in remember_patterns:
            m = re.match(pat, q, re.IGNORECASE)
            if m:
                fact = m.group(1).strip(" .!?\"'")
                # Ensure "remember my/i/the/that ..." is declarative, not a question ("remember what/when/how...")
                if fact and not re.match(r"^(?:what|when|where|who|why|how|if|whether|about)\b", fact, re.IGNORECASE):
                    if re.match(r"^(?:my|i|i'm|i\s+am|our|the|this|that|there|we|he|she|it|[a-z0-9_]+\s+is)\b", fact, re.IGNORECASE) or "that " in q_low[:16] or "memory" in q_low[:28]:
                        return {"tool": "remember_fact", "args": {"fact": fact}}

    # 3. Explicit long-term recall ("what do you remember about X", "do you remember my X", "did I tell you about X")
    if re.match(r"^(?:what\s+do\s+you\s+(?:know|remember)\s+about\s+me|list\s+(?:my\s+|all\s+)?memories)\s*\??$", q_low):
        return {"tool": "recall_memory", "args": {"query": "about me"}}

    recall_patterns = (
        r"^(?:what\s+do\s+you\s+remember|what\s+can\s+you\s+remember|do\s+you\s+remember)(?:\s+(?:about|for|of))?\s*(.+)$",
        r"^(?:what\s+did\s+i|did\s+i(?:\s+ever)?)\s+(?:tell\s+you|say|mention)\s+(?:about\s+)(.+)$",
        r"^(?:recall|retrieve|check|search)\s+(?:(?:in|from)\s+)?(?:your\s+|my\s+)?(?:memor(?:y|ies)|saved\s+facts?)\s*(?:about|for|of|matching)?\s*(.*)$",
        r"^recall\s+(?:what\s+i\s+(?:said|told\s+you)\s+about\s+|about\s+)?(.+)$",
    )
    for pat in recall_patterns:
        m = re.match(pat, q, re.IGNORECASE)
        if m:
            topic = (m.group(1) or "").strip(" .!?\"'")
            return {"tool": "recall_memory", "args": {"query": topic}}

    return None


# =============================================================================
# 2. DETERMINISTIC SAFEGUARD PIPELINE (Safeguards 1, 2, 3, 4)
# =============================================================================

def apply_safeguards(raw_calls: Optional[List[Dict[str, Any]]], user_query: str) -> List[Dict[str, Any]]:
    """Applies the deterministic multi-stage safeguard pipeline to raw tool calls."""
    if not raw_calls:
        raw_calls = []

    safeguarded_calls = []

    for call in raw_calls:
        if not isinstance(call, dict):
            continue
        tool = str(call.get("tool") or call.get("name") or "")
        args = call.get("args") or call.get("arguments") or {}
        if not isinstance(args, dict):
            args = {}

        # 1. Normalize tool name & specific semantic argument transformations
        raw_tool_low = tool.lower().strip()
        if raw_tool_low == "decrease_volume":
            clean_tool = "change_volume"
            amt = args.get("amount", args.get("step", 15))
            try:
                args = {"delta": -abs(int(re.sub(r"[^\d]", "", str(amt))))}
            except Exception:
                args = {"delta": -15}
        elif raw_tool_low == "increase_volume":
            clean_tool = "change_volume"
            amt = args.get("amount", args.get("step", 15))
            try:
                args = {"delta": abs(int(re.sub(r"[^\d]", "", str(amt))))}
            except Exception:
                args = {"delta": 15}
        elif raw_tool_low == "dim_brightness":
            clean_tool = "decrease_brightness"
            args = {"amount": 20}
        elif raw_tool_low == "mute_audio" and (args.get("mute") is False or "unmute" in user_query.lower()):
            clean_tool = "unmute_volume"
            args = {}
        elif raw_tool_low == "press_shortcut" and str(args.get("action") or "").strip().lower() in ("mute_audio", "mute"):
            clean_tool = "mute_volume"
            args = {}
        elif raw_tool_low == "press_shortcut" and str(args.get("action") or "").strip().lower() in ("unmute_audio", "unmute"):
            clean_tool = "unmute_volume"
            args = {}
        elif raw_tool_low in ("pop_window", "dismiss_popup"):
            clean_tool = "press_key"
            args = {"key": "escape"}
        elif raw_tool_low == "call_app":
            clean_tool = "set_reminder"
            c_target = args.get("name") or args.get("app") or "contact"
            args = {"message": f"call {c_target}", "time_str": args.get("time_str", "")}
        else:
            clean_tool = TOOL_CANONICAL_MAP.get(raw_tool_low, tool)

        # 2. Normalize app name if applicable
        for app_key in ("name", "app", "app_name"):
            if app_key in args and isinstance(args[app_key], str):
                app_norm = args[app_key].lower().strip()
                args[app_key] = APP_CANONICAL_MAP.get(app_norm, args[app_key])

        # 3. Argument Type Coercion & Bounds Clamping (Safeguard 4)
        if clean_tool in ("set_volume", "set_brightness") and "level" in args:
            try:
                lvl = int(re.sub(r"[^\d]", "", str(args["level"])))
                args["level"] = max(0, min(100, lvl))
            except Exception:
                pass

        if clean_tool in ("set_system_theme", "toggle_dark_mode"):
            q_low = user_query.lower()
            if any(w in q_low for w in ("what", "which", "is it", "check", "current", "show")):
                clean_tool = "get_system_theme"
                args = {}
            else:
                clean_tool = "set_system_theme"

        if clean_tool == "set_brightness":
            q_low = user_query.lower()
            if any(w in q_low for w in ("what", "check", "current", "show", "is the")) and not any(w in q_low for w in ("set", "turn", "change", "make", "dim", "brighten", "to")):
                clean_tool = "get_brightness"
                args = {}

        if clean_tool == "get_system_info":
            q_low = user_query.lower()
            if any(w in q_low for w in ("monitor", "monitors", "screen", "screens", "display", "displays")):
                clean_tool = "get_monitors_info"
                args = {}

        if clean_tool == "manage_window" and "action" in args:
            args["action"] = str(args["action"]).lower()
            if args["action"] == "close" and ("app" in args or "name" in args):
                clean_tool = "close_app"
                args = {"name": args.get("app") or args.get("name")}

        if clean_tool == "type_text" and "content" in args and "text" not in args:
            args["text"] = args["content"]
        elif clean_tool in ("remember_fact", "recall_memory", "forget_memory"):
            args = normalize_memory_tool_args(clean_tool, args)

        # Media Key Disambiguation vs Audio Volume Muting
        q_low = user_query.lower()
        if any(w in q_low for w in ("pause", "freeze")) and any(w in q_low for w in ("music", "song", "audio", "track", "playback")):
            clean_tool = "media_play_pause"
            args = {}
        elif any(w in q_low for w in ("resume", "unpause", "continue")) and any(w in q_low for w in ("music", "song", "audio", "track", "playback")):
            clean_tool = "media_play_pause"
            args = {}
        elif re.search(r'\bstop\s+(?:music|song|playback|track|audio)\b', q_low):
            clean_tool = "media_stop"
            args = {}
        elif re.search(r'\bnext\s+(?:track|song|music)\b', q_low) or q_low == "next track":
            clean_tool = "media_next_track"
            args = {}
        elif re.search(r'\b(?:previous|prev)\s+(?:track|song|music)\b', q_low) or q_low in ("previous track", "prev track"):
            clean_tool = "media_prev_track"
            args = {}

        # Music Play & Platform Disambiguation (Spotify / YouTube Music / Local)
        if clean_tool in ("play_music", "search_in_browser"):
            if any(w in q_low for w in ("play", "song", "music", "spotify", "youtube")):
                clean_tool = "play_music"
                # Target platform extraction
                plat = "auto"
                if "spotify" in q_low:
                    plat = "spotify"
                elif "youtube music" in q_low or "yt music" in q_low:
                    plat = "youtube"
                elif "youtube" in q_low or "yt" in q_low:
                    plat = "youtube"
                elif "local" in q_low:
                    plat = "local"
                args["platform"] = plat

                # Optional browser target extraction ("in brave", "brave browser")
                _bm = re.search(r'\b(brave|chrome|google\s+chrome|edge|microsoft\s+edge|firefox)(?:\s+browser)?\b', q_low)
                if _bm and not args.get("browser"):
                    _b_tok = _bm.group(1).strip()
                    args["browser"] = "chrome" if "chrome" in _b_tok else ("edge" if "edge" in _b_tok else _b_tok)

                # Clean query string
                raw_q = str(args.get("query") or user_query).strip()
                cleaned_q = re.sub(r'^(?:play|listen\s+to)\s+', '', raw_q, flags=re.IGNORECASE)
                cleaned_q = re.sub(r'(?:,?\s*(?:in|on|using|with)\s+)?(?:brave|chrome|google\s+chrome|edge|microsoft\s+edge|firefox)(?:\s+browser)?[.!?]*$', '', cleaned_q, flags=re.IGNORECASE).strip(" ,.!?")
                cleaned_q = re.sub(r'\s+(?:on|in)\s+(?:spotify|youtube\s+music|youtube|yt)\s*$', '', cleaned_q, flags=re.IGNORECASE).strip(" ,.!?")
                if cleaned_q:
                    args["query"] = cleaned_q

        # Multi-Monitor Screenshot Extraction
        if clean_tool in ("take_screenshot", "capture_screen", "capture_monitor_screenshot"):
            mon_match = re.search(r'\b(?:screen|monitor|display)\s*(\d+)\b', q_low)
            if mon_match:
                clean_tool = "capture_monitor_screenshot"
                args["monitor_index"] = int(mon_match.group(1))
            elif any(w in q_low for w in ("all monitors", "all screens", "every monitor", "entire desktop", "all displays")):
                clean_tool = "capture_monitor_screenshot"
                args["all_monitors"] = True

        safeguarded_calls.append({"tool": clean_tool, "args": args})

    # Safeguard 4.5: Verb Polarity Consistency Guardrail
    # If the user prompt is purely opening ("open chrome and notepad") without any closing words,
    # prevent the model from hallucinating close_app for continuation items (and vice-versa).
    q_lower = user_query.lower()
    has_close_word = bool(re.search(r"\b(?:close|quit|kill|exit|stop|terminate|shut)\b", q_lower))
    has_open_word = bool(re.search(r"\b(?:open|launch|start)\b", q_lower))

    if has_open_word and not has_close_word:
        for c in safeguarded_calls:
            if c.get("tool") in ("close_app", "kill_app"):
                c["tool"] = "launch_app"
            elif c.get("tool") == "manage_window" and c.get("args", {}).get("action") == "close":
                c["tool"] = "launch_app"
                c["args"] = {"name": c.get("args", {}).get("app") or c.get("args", {}).get("name")}
    elif has_close_word and not has_open_word:
        for c in safeguarded_calls:
            if c.get("tool") in ("launch_app", "open_app"):
                c["tool"] = "close_app"
            elif c.get("tool") == "press_shortcut":
                act_str = str(c.get("args", {}).get("action", "")).lower()
                if "task" in act_str or ("task manager" in q_lower and act_str in ("close", "exit", "quit")):
                    c["tool"] = "close_app"
                    c["args"] = {"name": "task manager"}

    # Safeguard 3: Explicit Memory or Action-over-Chitchat Precedence Check
    # If the model output nothing or ONLY chat_response, recover explicit memory or imperative commands:
    if not safeguarded_calls or (len(safeguarded_calls) == 1 and safeguarded_calls[0]["tool"] == "chat_response"):
        mem_action = extract_explicit_memory_action(user_query)
        if mem_action:
            return [mem_action]
    if len(safeguarded_calls) == 1 and safeguarded_calls[0]["tool"] == "chat_response":
        q_lower = user_query.lower()
        extracted_actions = []
        for pat, tool_name, arg_fn in ACTION_PATTERNS:
            match = re.search(pat, q_lower)
            if match:
                try:
                    args = arg_fn(match)
                    if "name" in args and isinstance(args["name"], str):
                        args["name"] = APP_CANONICAL_MAP.get(args["name"], args["name"])
                    extracted_actions.append({"tool": tool_name, "args": args})
                except Exception:
                    pass
        if extracted_actions:
            # Replace pure greeting with the actual requested action!
            safeguarded_calls = extracted_actions

    # Safeguard 5: Project Workspace Routing (D:\Projects)
    # Requires explicit 'workspace', 'project', or 'workstation' keyword so it NEVER overlaps with normal app launches.
    # Handles Whisper punctuation/commas (e.g. "open project, desktop, LLM in VS Code.")
    q_ws = re.sub(r"[,!?]+", " ", user_query).strip().rstrip(".")
    q_ws = re.sub(r"\s+", " ", q_ws)
    editor_m = re.search(
        r"\b(?:in|with|using)\s+(antigravity|agy|vscode|vs\s*code|code|zed|cursor|windsurf)\b",
        q_ws,
        re.IGNORECASE,
    )
    requested_editor = None
    if editor_m:
        ed_raw = editor_m.group(1).lower().replace(" ", "")
        requested_editor = "code" if ed_raw in ("vscode", "code") else ("antigravity" if ed_raw == "agy" else ed_raw)
        q_ws_clean = re.sub(r"\s+", " ", (q_ws[:editor_m.start()] + " " + q_ws[editor_m.end():])).strip()
    else:
        q_ws_clean = q_ws

    ws_create_m = re.search(
        r"\b(?:create|new|init|make)\s+(?:a\s+)?(?:(?:workspace|project|workstation)\s+(?:called\s+|named\s+)?([a-zA-Z0-9_\-\.\s]+?)|([a-zA-Z0-9_\-\.\s]+?)\s+(?:workspace|project|workstation))(?:\s+(?:and|with)\b.*)?$",
        q_ws_clean,
        re.IGNORECASE,
    )
    ws_open_m = re.search(
        r"\b(?:open|launch|start|load|switch\s+to)\s+(?:the\s+|my\s+)?(?:(?:workspace|project|workstation)\s+(?:called\s+|named\s+)?([a-zA-Z0-9_\-\.\s]+?)|([a-zA-Z0-9_\-\.\s]+?)\s+(?:workspace|project|workstation))(?:\s+(?:and|with)\b.*)?$",
        q_ws_clean,
        re.IGNORECASE,
    )
    ws_list_m = re.search(r"\b(?:list|show)\s+(?:all\s+|my\s+)?(?:workspaces|projects|workstations)\b", q_ws_clean, re.IGNORECASE)
    layout_presets = {"coding", "research", "focus", "clean", "dual_screen_coding", "dual_screen"}

    if ws_create_m:
        proj = (ws_create_m.group(1) or ws_create_m.group(2) or "").strip(" .'\"")
        if proj:
            c_args: Dict[str, Any] = {"project_name": proj}
            if requested_editor:
                c_args["editor"] = requested_editor
            return [{"tool": "create_project_workspace", "args": c_args}]
    elif ws_open_m:
        proj = (ws_open_m.group(1) or (ws_open_m.group(2) if ws_open_m.lastindex and ws_open_m.lastindex >= 2 else "") or "").strip(" .'\"")
        if proj and proj.lower() not in layout_presets:
            o_args: Dict[str, Any] = {"project_name": proj}
            if requested_editor:
                o_args["editor"] = requested_editor
            return [{"tool": "open_project_workspace", "args": o_args}]
    elif ws_list_m:
        return [{"tool": "list_project_workspaces", "args": {}}]

    # Safeguard 6: Morning Brief
    if re.search(r"\b(?:morning\s+brief(?:ing)?|daily\s+brief(?:ing)?)\b", q_ws, re.IGNORECASE):
        return [{"tool": "morning_brief", "args": {}}]

    return safeguarded_calls


# =============================================================================
# 3. MODEL CASCADE & FALLBACK ENGINE (Safeguard 5)
# =============================================================================

def query_with_fallback(
    prompt: str,
    primary_model: str = DEFAULT_PRIMARY_MODEL,
    fallback_model: Optional[str] = DEFAULT_FALLBACK_MODEL,
    endpoint: str = OLLAMA_ENDPOINT,
    session: Optional[requests.Session] = None,
    timeout: float = 6.0,
) -> Tuple[List[Dict[str, Any]], str]:
    """Queries primary 0.5B model and applies deterministic safeguards.
    Cascade is only attempted if a fallback_model is explicitly configured.
    (friday:1.5b eliminated to reserve 4GB VRAM budget for friday-vision:latest).
    """
    s = session or requests.Session()

    def _call_ollama(model: str) -> Optional[List[Dict[str, Any]]]:
        payload = {
            "model": model,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": 0.0, "top_k": 1, "top_p": 0.95, "num_predict": 128},
        }
        try:
            resp = s.post(endpoint, json=payload, timeout=timeout)
            if resp.status_code == 404:
                alt_model = "friday:latest" if model != "friday:latest" else "friday:0.5b-ultimate"
                payload["model"] = alt_model
                resp = s.post(endpoint, json=payload, timeout=timeout)
            if resp.status_code != 200:
                return None
            raw = resp.json().get("response", "").strip()
            if raw.startswith("[") and not raw.endswith("]"):
                raw += "]"
            return json.loads(raw)
        except Exception as e:
            logger.debug(f"[Safeguards] Call to {model} failed: {e}")
            return None

    # Step 1: Query Primary 0.5B Model (~250-320 ms)
    primary_calls = _call_ollama(primary_model)
    safeguarded = apply_safeguards(primary_calls, prompt) if primary_calls else []

    # Step 2: Check if Primary Output is Missing or Dropped on Complex Conjunction Chains (Safeguard 5)
    # A chain is suspected incomplete if prompt has conjunctions ("after that", "and then", "followed by")
    # but model output fewer tools than clauses.
    conjunction_count = len(re.findall(r"\b(?:after that|and then|then|followed by)\b", prompt.lower()))
    is_suspected_dropout = conjunction_count >= 1 and len(safeguarded) <= 1

    if (not safeguarded or is_suspected_dropout) and fallback_model:
        # Step 3: Optional Cascade if fallback_model is explicitly configured
        fallback_calls = _call_ollama(fallback_model)
        if fallback_calls:
            fb_safeguarded = apply_safeguards(fallback_calls, prompt)
            if fb_safeguarded and len(fb_safeguarded) >= len(safeguarded):
                return fb_safeguarded, fallback_model

    return safeguarded, primary_model
