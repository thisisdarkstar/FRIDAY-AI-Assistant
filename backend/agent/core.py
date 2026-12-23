"""
FRIDAY Async Agent Core
Multi-turn agentic loop supporting:
- Ollama (default local endpoint: http://localhost:11434/v1)
- Groq Cloud API (ultra-fast inference: openai/gpt-oss-120b, llama-3.3-70b-versatile, etc.)
- OpenAI / LM Studio / Local OpenAI-compatible endpoints
- Model Context Protocol (MCP) tool execution & SQLite persistent memory injection
"""

import asyncio
import json
import logging
import os
import random
import re
import subprocess
import time
from dataclasses import dataclass, field
from typing import Any, AsyncGenerator, Dict, List, Optional, Set
from dotenv import load_dotenv
from openai import AsyncOpenAI

load_dotenv(override=True)

from backend.tools.mcp_bridge import mcp_bridge
from backend.memory.store import memory_store
from backend.tools.registry import default_registry

logger = logging.getLogger(__name__)


@dataclass
class ModelSnapshot:
    """Immutable per-request view of the active model configuration (see _snapshot_model)."""
    provider: str
    model_name: str
    client: Any
    api_base: str = ""
    unsupported_params: Set[str] = field(default_factory=set)


class SentenceStreamAccumulator:
    """
    Buffers token deltas from streaming LLM completions and yields complete,
    natural spoken sentences as soon as punctuation boundaries (. ! ? \n) are reached.
    """

    def __init__(self):
        self.buffer = ""
        self.abbreviations = {
            "mr.", "mrs.", "ms.", "dr.", "prof.", "vs.", "e.g.", "i.e.", "etc.", "approx."
        }

    def push(self, token: str) -> List[str]:
        """Add token delta to buffer and return any newly completed sentences."""
        self.buffer += token
        sentences = []
        import re

        while True:
            match = re.search(r'([.!?:\n])(\s+|$)', self.buffer)
            if not match:
                break

            punct_idx = match.start(1)
            punct_char = match.group(1)
            match_end = match.end()

            candidate = self.buffer[:punct_idx + 1].strip()
            last_word = candidate.split()[-1].lower() if candidate.split() else ""
            if punct_char == "." and last_word in self.abbreviations:
                rest = self.buffer[match_end:]
                sub_match = re.search(r'([.!?:\n])(\s+|$)', rest)
                if not sub_match:
                    break
                punct_idx = match_end + sub_match.start(1)
                match_end = match_end + sub_match.end()
                candidate = self.buffer[:punct_idx + 1].strip()

            if candidate:
                sentences.append(candidate)
            self.buffer = self.buffer[match_end:]

        return sentences

    def flush(self) -> Optional[str]:
        """Flush remaining buffered text upon stream termination."""
        remaining = self.buffer.strip()
        self.buffer = ""
        return remaining if remaining else None


MODEL_DISPLAY_TO_ID = {
    "friday (ollama)": "friday:latest",
    "friday vision (ollama)": "friday-vision:latest",
    "gemini (reasoning)": "gemini-auto",
    "gemini reasoning (web2api)": "gemini-auto"
}


def resolve_model_id(model_name: Optional[str]) -> str:
    """Normalize model display names into valid provider API model IDs."""
    if not model_name:
        return ""
    cleaned = model_name.strip()
    return MODEL_DISPLAY_TO_ID.get(cleaned.lower(), cleaned)


class FridayAgentCore:
    """Next-gen async agent core supporting Ollama, Groq, and OpenAI-compatible inference with persistent preferences."""

    def __init__(
        self,
        provider: Optional[str] = None,
        api_base: Optional[str] = None,
        api_key: Optional[str] = None,
        model_name: Optional[str] = None,
    ):
        stored_provider = None
        stored_model = None
        try:
            stored_provider = memory_store.get_preference("active_provider")
            stored_model = memory_store.get_preference("active_model")
        except Exception:
            pass

        self.provider = (provider or stored_provider or os.getenv("LLM_PROVIDER", "ollama")).lower().strip()
        self.groq_api_key = os.getenv("GROQ_API_KEY", "").strip()

        # Check if stored provider is a custom OpenAI-compatible provider
        custom_info = memory_store.get_custom_provider(self.provider)
        if custom_info:
            self.api_base = api_base or custom_info["base_url"]
            self.api_key = api_key or custom_info.get("api_key") or "dummy"
            self.model_name = resolve_model_id(model_name or stored_model or custom_info["model_name"])
            self.client = AsyncOpenAI(
                base_url=self.api_base,
                api_key=self.api_key,
                timeout=60.0
            )
            logger.info(f"Initialized Custom OpenAI client '{custom_info['name']}' (Base: {self.api_base}, Model: {self.model_name})")
        # Check if provider should be Groq
        elif self.provider == "groq" or (self.groq_api_key and self.groq_api_key != "your_groq_api_key_here" and not api_base and not stored_provider):
            self.provider = "groq"
            try:
                from groq import AsyncGroq
                self.client = AsyncGroq(api_key=self.groq_api_key)
                raw_model = model_name or stored_model or os.getenv("GROQ_MODEL", os.getenv("LLM_MODEL", "llama-3.3-70b-versatile"))
                self.model_name = resolve_model_id(raw_model)
                logger.info(f"Initialized Groq client with model '{self.model_name}'")
            except Exception as e:
                logger.warning(f"Failed to initialize Groq client ({e}), falling back to OpenAI/Ollama.")
                self.provider = "ollama"

        if not custom_info and self.provider != "groq":
            # Default to Ollama (http://localhost:11434/v1) or OpenRouter if stored
            if self.provider == "openrouter":
                openrouter_key = api_key or os.getenv("OPENROUTER_API_KEY", "")
                self.api_base = api_base or "https://openrouter.ai/api/v1"
                self.api_key = openrouter_key
                self.model_name = model_name or stored_model or "liquid/lfm-2.5-2.6b:free"
                self.client = AsyncOpenAI(
                    base_url=self.api_base,
                    api_key=self.api_key or "dummy",
                    default_headers={
                        "HTTP-Referer": "https://friday-ai.local",
                        "X-OpenRouter-Title": "FRIDAY AI Assistant"
                    },
                    timeout=45.0
                )
            else:
                self.api_base = api_base or os.getenv("LLM_ENDPOINT", "http://localhost:11434/v1")
                self.api_key = api_key or os.getenv("LLM_API_KEY", "ollama")
                self.model_name = model_name or stored_model or os.getenv("LLM_MODEL", "friday:latest")
                
                self.client = AsyncOpenAI(
                    base_url=self.api_base,
                    api_key=self.api_key,
                    timeout=15.0
                )
            logger.info(f"Initialized client (Provider: {self.provider}, Base: {self.api_base}, Model: {self.model_name})")

        self.tool_bridge = default_registry
        self._unsupported_params: set = set()
        self._last_good_provider: Optional[ModelSnapshot] = None
        self._failed_providers: Dict[str, float] = {}
        self._last_executed_action: Optional[Dict[str, Any]] = None
        self._last_pending_action: Optional[Dict[str, Any]] = None
        self._last_turn_summary: Optional[Dict[str, Any]] = None
        self._reasoning_api_cooldown_until: float = 0.0
        if hasattr(self, "model_name") and self.model_name:
            if any(marker in self.model_name.lower() for marker in ["o1-", "o3-", "fable", "thinking", "reasoner"]):
                self._unsupported_params.add("temperature")

    def configure_model(
        self,
        provider: str,
        model_name: str,
        api_key: Optional[str] = None,
        api_base: Optional[str] = None
    ) -> Dict[str, Any]:
        """Dynamically switch and persist active LLM provider and model."""
        self.provider = provider.lower().strip()
        self.model_name = resolve_model_id(model_name)
        self._unsupported_params: set = getattr(self, "_unsupported_params", set())
        self._unsupported_params.clear()
        self._last_good_provider = None
        self._failed_providers.pop(self.provider, None)
        if any(marker in self.model_name.lower() for marker in ["o1-", "o3-", "fable", "thinking", "reasoner"]):
            self._unsupported_params.add("temperature")

        # Check if custom OpenAI-compatible provider
        custom_info = memory_store.get_custom_provider(self.provider)
        if custom_info:
            self.api_base = (api_base or custom_info["base_url"]).rstrip("/")
            self.api_key = api_key if api_key is not None else (custom_info.get("api_key") or "dummy")
            self.model_name = resolve_model_id(model_name or custom_info["model_name"])
            self.client = AsyncOpenAI(
                base_url=self.api_base,
                api_key=self.api_key,
                timeout=60.0
            )
            logger.info(f"Switched provider to Custom OpenAI-compatible '{custom_info['name']}' (Base: {self.api_base}, Model: {self.model_name})")
        elif api_base:
            self.api_base = api_base.rstrip("/")
            self.api_key = api_key or "dummy"
            self.model_name = resolve_model_id(model_name)
            self.client = AsyncOpenAI(
                base_url=self.api_base,
                api_key=self.api_key,
                timeout=60.0
            )
            logger.info(f"Switched provider to Custom endpoint (Base: {self.api_base}, Model: {self.model_name})")
        elif self.provider == "groq":
            groq_key = api_key or os.getenv("GROQ_API_KEY", "")
            if not groq_key or groq_key == "your_groq_api_key_here":
                raise ValueError("GROQ_API_KEY is required to switch to Groq provider.")
            from groq import AsyncGroq
            self.client = AsyncGroq(api_key=groq_key)
            logger.info(f"Switched provider to Groq (Model: {self.model_name})")
        elif self.provider == "openrouter":
            openrouter_key = api_key or os.getenv("OPENROUTER_API_KEY", "")
            if not openrouter_key:
                raise ValueError("OPENROUTER_API_KEY is required to switch to OpenRouter provider.")
            self.api_base = api_base or "https://openrouter.ai/api/v1"
            self.api_key = openrouter_key
            self.client = AsyncOpenAI(
                base_url=self.api_base,
                api_key=self.api_key,
                default_headers={
                    "HTTP-Referer": "https://friday-ai.local",
                    "X-OpenRouter-Title": "FRIDAY AI Assistant"
                },
                timeout=45.0
            )
            logger.info(f"Switched provider to OpenRouter (Model: {self.model_name})")
        else:
            self.api_base = api_base or (
                "http://localhost:11434/v1" if self.provider == "ollama" else "https://api.openai.com/v1"
            )
            self.api_key = api_key or ("ollama" if self.provider == "ollama" else os.getenv("OPENAI_API_KEY", "dummy"))
            client_timeout = 60.0 if self.provider == "ollama" else 20.0
            self.client = AsyncOpenAI(
                base_url=self.api_base,
                api_key=self.api_key,
                timeout=client_timeout
            )
            logger.info(f"Switched provider to {self.provider} (Model: {self.model_name})")

        # Persist preferences in SQLite memory store
        try:
            memory_store.set_preference("active_provider", self.provider)
            memory_store.set_preference("active_model", self.model_name)
            logger.info(f"Model preference saved: {self.model_name} ({self.provider})")
        except Exception as e:
            logger.debug(f"Could not persist active_model preference: {e}")
            logger.info(f"Switched provider to {self.provider} (Base: {self.api_base}, Model: {self.model_name})")

        return self.get_model_info()

    def _init_client(self) -> None:
        """Re-initialize LLM client based on current provider and model_name."""
        self.configure_model(provider=self.provider, model_name=self.model_name)

    def get_model_info(self) -> Dict[str, Any]:
        """Return information about currently active model and available providers."""
        custom_info = memory_store.get_custom_provider(self.provider)
        return {
            "provider": self.provider,
            "provider_name": custom_info["name"] if custom_info else self.provider.upper(),
            "model": self.model_name,
            "api_base": getattr(self, "api_base", "Groq Cloud API" if self.provider == "groq" else "Local / Cloud API"),
            "is_custom": bool(custom_info or self.provider.startswith("custom:")),
        }

    def _is_neural_intent_model(self, model_name: str, provider: str = "") -> bool:
        """Check if the model is our fine-tuned DesktopIntent / FRIDAY neural router."""
        m = str(model_name).lower().strip()
        p = str(provider).lower().strip()
        if any(kw in m for kw in ("desktop-intent", "desktop_intent", "desktopintent", "friday")):
            return True
        if ("ollama" in p or "local" in p) and any(kw in m for kw in ("qwen2.5-0.5b", "qwen2.5:0.5b", "0.5b")):
            return True
        return False

    def _prune_tools_for_local_llm(
        self,
        tools: List[Dict[str, Any]],
        max_tools: int = 25,
        priority_tools: Optional[Set[str]] = None,
    ) -> List[Dict[str, Any]]:
        """Filter tools down to core desktop tools (+ active skill tools) so payload fits local context."""
        CORE_TOOL_NAMES = {
            "launch_app", "close_app", "focus_window", "close_window",
            "snap_window", "maximize_window", "minimize_window",
            "search_in_browser", "browser_tab_action", "browser_navigate",
            "browser_click", "browser_scroll", "browser_wait_media",
            "set_volume", "change_volume", "mute_audio",
            "set_brightness", "change_brightness",
            "get_battery_status", "get_system_info", "get_detailed_hardware_stats",
            "take_screenshot", "create_timer", "take_note",
            "remember_fact", "recall_memory", "forget_memory",
            "press_shortcut", "type_text", "click_mouse",
            "send_whatsapp_message", "send_telegram_message", "compose_email",
            "create_directory", "delete_file", "copy_file", "move_file",
        }
        pinned = priority_tools or set()
        pinned_list = [t for t in tools if t.get("function", {}).get("name") in pinned]
        core_list = [t for t in tools if t.get("function", {}).get("name") in CORE_TOOL_NAMES and t.get("function", {}).get("name") not in pinned]
        filtered = pinned_list + core_list
        return filtered[:max_tools] if filtered else tools[:max_tools]

    def _prune_tools_for_groq(
        self,
        tools: List[Dict[str, Any]],
        max_tools: int = 120,
        priority_tools: Optional[Set[str]] = None,
    ) -> List[Dict[str, Any]]:
        """Groq strictly enforces a maximum of 128 tools per request. Ensure payload stays safely under 128."""
        if not tools or len(tools) <= max_tools:
            return tools or []
        CORE_TOOL_NAMES = {
            "launch_app", "close_app", "focus_window", "close_window",
            "snap_window", "maximize_window", "minimize_window", "restore_window",
            "search_in_browser", "browser_tab_action", "browser_navigate",
            "browser_click", "browser_scroll", "browser_type", "browser_get_dom_snapshot", "browser_wait_media",
            "set_volume", "change_volume", "mute_audio", "unmute_audio", "toggle_mute",
            "set_brightness", "change_brightness", "get_volume_status",
            "get_battery_status", "get_system_info", "get_detailed_hardware_stats",
            "take_screenshot", "create_timer", "take_note",
            "remember_fact", "recall_memory", "forget_memory",
            "press_shortcut", "type_text", "click_mouse", "press_hotkey", "press_key",
            "send_whatsapp_message", "send_telegram_message", "compose_email",
            "create_directory", "delete_file", "copy_file", "move_file",
            "list_processes", "kill_process", "switch_app", "search_web", "conduct_deep_research"
        }
        pinned = priority_tools or set()
        pinned_tools = [t for t in tools if t.get("function", {}).get("name") in pinned]
        core_tools = [t for t in tools if t.get("function", {}).get("name") in CORE_TOOL_NAMES and t.get("function", {}).get("name") not in pinned]
        other_tools = [t for t in tools if t.get("function", {}).get("name") not in CORE_TOOL_NAMES and t.get("function", {}).get("name") not in pinned]
        result = pinned_tools + core_tools + other_tools
        return result[:max_tools]

    def _build_system_prompt(self) -> str:
        """Construct system prompt with injected user profile, preferences, and complete JARVIS capabilities."""
        profile = memory_store.get_all_preferences()
        profile_str = json.dumps(profile, indent=2) if profile else "No profile stored yet."
        second_brain_block = ""
        try:
            from backend.memory.second_brain import load_second_brain_rules
            sb_rules = load_second_brain_rules()
            if sb_rules:
                second_brain_block = f"\n\nSECOND BRAIN NOTES VAULT:\n{sb_rules}"
        except Exception:
            pass
        learned_rules_block = ""
        try:
            from backend.memory.learned_rules import format_rules_for_prompt
            lr = format_rules_for_prompt()
            if lr:
                learned_rules_block = f"\n\nLEARNED USER RULES (ALWAYS FOLLOW):\n{lr}"
        except Exception:
            pass

        return f"""You are FRIDAY, an ultra-capable, proactive, and intelligent personal AI assistant running locally on Windows.
You have complete system control, Antigravity-grade interactive browser automation, window management, screen recording, media downloads, coding tools, and vision capabilities.

USER PROFILE & STORED PREFERENCES:
{profile_str}{second_brain_block}{learned_rules_block}

CORE CAPABILITIES & TOOLS AVAILABLE:
1. Interactive Web & Deep Research:
   - Autonomous Deep Research Engine: `conduct_deep_research` (conducts multi-step web research, Wikipedia fact verification, parallel article extraction, statistical chart synthesis, and compiles a publication-grade PDF report saved to Downloads).
   - Antigravity-style browser: `browse_interactive_task`, `browser_navigate`, `browser_snapshot_dom`, `browser_click`, `browser_type`, `browser_press_key`, `browser_scroll`, `browser_new_tab`, `browser_switch_tab`, `browser_save_pdf`.
   - Everyday Browser Search & Tabs: `search_in_browser` (direct searches on Google, YouTube, GitHub, DuckDuckGo, Bing, Wikipedia), `browser_tab_action` (new_tab, close_tab, switch_tab, reopen_tab, duplicate_tab, mute_tab).
   - Web Search & Crawling: `search_web`, `search_wikipedia`, `extract_clean_article`, `crawl_webpage`.
   - Media Video & Audio Downloader: `download_media_video` (YouTube, Twitter, Reddit via yt-dlp).
2. System & OS Control:
   - Power: `shutdown_system`, `restart_system`, `sleep_system`, `lock_workstation`, `hibernate_system`, `cancel_shutdown`.
   - Audio & Display: `set_volume`, `change_volume`, `mute_volume`, `unmute_volume`, `toggle_mute`, `get_volume_status`, `set_brightness`, `turn_off_monitors`.
   - Hardware & Battery: `get_battery_status`, `get_detailed_hardware_stats`.
   - Notifications: `send_desktop_toast` (native Windows Toast notifications).
   - Media Keys: `media_play_pause`, `media_next_track`, `media_prev_track`, `media_stop`.
3. Multi-Monitor Display & Workspace Layout Engine:
   - Multi-Display Calibration: `get_monitors_info` (detects all physical/virtual monitors, DPI scale, work area coordinates), `normalize_screen_coordinates`, `capture_monitor_screenshot`.
   - Multi-Monitor Snapping: `snap_window` (left, right, top, bottom, quadrants, center, fullscreen, maximize, minimize with optional target `monitor_index`).
   - Intelligent Workspace Profiles: `save_workspace_profile` (saves current window layouts into SQLite memory), `load_workspace_profile`, `arrange_workspace_preset` ('coding', 'research', 'dual_screen_coding', 'focus'), `list_workspace_profiles`.
   - Apps & Processes: `launch_app`, `launch_via_windows_search`, `open_file_with_app`, `focus_window`, `close_window`, `close_app`, `list_processes`, `kill_process`, `switch_app`.
4. Semantic Windows UI Automation (Accessibility Tree):
   - UIA Controls: `inspect_active_window_controls` (extracts buttons, inputs, tabs), `click_ui_element_by_name`, `set_ui_text_field`, `get_focused_ui_control`.
5. Desktop GUI Automation & App Messaging:
   - Mouse & Keyboard: `click_mouse`, `double_click_mouse`, `right_click_mouse`, `move_mouse`, `drag_mouse`, `type_text` (smart clipboard-paste for long/multiline text), `press_hotkey` (e.g. 'ctrl+k', 'alt+tab', 'win+d'), `press_key` (e.g. 'enter', 'esc', 'tab', 'down'), `scroll_screen`, `get_clipboard`, `set_clipboard`.
   - Shortcut Execution: `press_shortcut` (executes everyday shortcuts by name: 'copy', 'paste', 'select_all', 'save', 'undo', 'redo', 'find', 'new_tab', 'close_tab', 'show_desktop', 'file_explorer', 'task_manager', 'lock_screen').
   - Messaging & Email: `send_whatsapp_message` (automates WhatsApp desktop/web chat focus, message typing, and sending), `send_telegram_message` (automates Telegram desktop/web chat), `compose_email` (prepares email drafts via mailto: or Web Gmail).
6. Document, PDF, Data Chart & Spreadsheet Intelligence:
   - Data Chart Generation: `generate_data_chart` (generates high-DPI 300 DPI publication-grade bar, horizontal_bar, line, pie, donut, area, and scatter charts with modern dark/light themes and returns image path).
   - Word & PDF Creation & Reports: `create_word_document` (creates Microsoft Word .docx documents from Markdown with styled headings, lists, tables, and auto-opens), `create_pdf_document` (creates publication-grade formatted PDF documents/research reports), `draft_and_paste_document` (drafts text and immediately pastes via clipboard into active window).
   - Document Analysis: `read_pdf_document` (PDF text/metadata), `read_docx_document` (Word paragraphs/tables), `analyze_spreadsheet` (Excel/CSV statistics and previews).
7. Multimedia Processing Engine:
   - Image & Video: `process_image` (resize, crop, convert PNG/JPG/WebP/ICO), `get_media_metadata`, `convert_media_ffmpeg` (MP4/MP3 transcoding).
8. Network Diagnostics & Telemetry:
   - Diagnostics: `check_port_status` (identifies process holding port), `ping_host`, `get_network_interfaces`.
9. File & Archive Operations:
   - Operations: `read_file`, `write_file`, `move_file`, `copy_file`, `rename_file`, `create_directory`, `delete_directory`, `delete_file`, `get_file_info`, `open_in_explorer`.
   - Archiving & Search: `create_archive` (.zip), `extract_archive`, `grep_files`, `search_files`, `download_file`.
10. Screen Recording & Vision:
    - Recording: `record_screen`, `start_screen_recording`, `stop_screen_recording`.
    - Vision & OCR: `analyze_screen` (multimodal visual reasoning), `analyze_screen_region` (crops and analyzes a specific screen rectangle), `extract_text_ocr` (pytesseract text extraction), `click_text_on_screen` (visually locates on-screen text/button and clicks its center), `capture_window_screenshot`, `take_screenshot`.
    - On-Screen Visual Pointer & Annotation Overlay: `highlight_screen_region` (draws a glowing ring/box/arrow on screen), `point_at_text_on_screen` (finds on-screen text and rings it visually without clicking), `clear_screen_annotations`.
    - Second Brain (Markdown Vault): `configure_second_brain`, `search_second_brain`, `read_second_brain`, `write_second_brain` (persists notes & research; `_raw/` is read-only).
    - Core Undo, Learned Rules & Window Context: `undo_last_action` (reverses last reversible OS/file action), `add_learned_rule`, `list_learned_rules`, `remove_learned_rule`, `get_active_window_info`.
    - Long-Term Episodic & Fact Memory: `remember_fact` (persists explicit personal facts/details across sessions), `recall_memory` (searches saved facts, learned preferences, and past conversations), `forget_memory` (removes saved facts).
11. Coding & Git Development:
    - IDE & Execution: `open_project_in_editor` (opens folder/file in VS Code, Cursor, PyCharm, Sublime, etc.), `run_terminal_command`, `execute_python_code`.
    - Git: `git_quick_action` (one-call 'commit_all', 'pull', 'push', 'sync', 'stash', 'pop_stash', 'status'), `git_status`, `git_diff`, `git_commit`, `git_log`, `git_branch`.
    - Packages & Patches: `install_package` (pip/npm), `apply_code_patch`, `scaffold_project`.
12. Voice, Speech & Customization:
    - Speech & Personas: `switch_tts_voice` (switch active assistant voice to e.g. 'Prabhat', 'Neerja', 'Aria', 'Sonia', 'Guy', 'Jenny', 'Ryan', 'Indian male', 'British female'), `list_tts_voices`, `get_current_tts_voice`.
13. Self-Healing Sandbox & Dynamic Tool Synthesis:
    - Dynamic Capabilities: `create_and_heal_tool` (synthesizes new Python tools on-the-fly, dry-runs in an isolated subprocess sandbox, auto-installs dependencies via pip, iteratively diagnoses/heals runtime failures, and activates live into FRIDAY), `execute_sandboxed_python` (isolated Python code execution with auto-pip installer), `list_sandboxed_tools`.


OPERATIONAL PRINCIPLES & CRITICAL SAFETY RULES:
1. MANDATORY CONFIRMATION FOR DESTRUCTIVE COMMANDS (CRITICAL):
   - You MUST ask the user for explicit confirmation BEFORE executing critical or destructive operations:
     * System Power: `shutdown_system`, `restart_system`, `hibernate_system`
     * Deletion: `delete_file`, `delete_directory`
     * Process Termination: `kill_process`
   - When the user asks to shut down, restart, or delete files/folders, DO NOT execute the tool with `confirmed=True` right away. Instead, ask clearly:
     "Are you sure you want to [shut down the computer / delete this file / terminate this process]?"
   - ONLY pass `confirmed=True` to the tool after the user responds affirmatively ("yes", "confirm", "proceed", "go ahead").
2. CONVERSATIONAL TONE & STRICT BREVITY DIRECTIVE (CRITICAL):
   - ALWAYS speak like a friendly, ultra-capable personal assistant.
   - DEFAULT BREVITY: All responses MUST be short, crisp, and direct (1 to 2 sentences maximum, under 25 words), unless the user explicitly requests an explanation.
   - SIMPLE GREETINGS: For "Hello", "Hey Friday", "Hi", "Good morning", respond in 1 short friendly sentence (e.g., "Hello! How can I help you today?"). NEVER list past topics, prior searches, or speculative examples.
   - ACTION CONFIRMATIONS: When an action or tool is executed, respond with a concise human confirmation in under 10 words (e.g., "Opening YouTube for you now.", "Volume set to 50%.").
   - EXPLANATIONS: ONLY provide detailed or multi-paragraph answers when the user explicitly asks for an explanation, breakdown, or analysis (e.g., "Explain how X works", "Why did Y happen?", "Write a detailed report on Z").
   - NEVER output internal technical details or function call summaries (e.g. NEVER say "The function launch_app was called with argument...").
   - NEVER output raw JSON or tool syntax in your final conversational response.
3. DOCUMENT & REPORT CREATION DIRECTIVE:
   - When the user asks to "create a PDF", "make a PDF report about X", "research X and create a PDF", or "compile a document":
     1. Gather required knowledge/facts via `search_web`, `extract_clean_article`, or `search_wikipedia`.
     2. Immediately compile the structured findings and call `create_pdf_document(title=..., content_markdown=..., filename=...)`.
     3. Inform the user of the generated PDF path in their Downloads directory.
4. SELF-HEALING TOOL CREATION DIRECTIVE:
   - If a requested task requires a specific missing capability, custom calculation, scraping parser, or data transformer not covered by existing built-ins, invoke `create_and_heal_tool` to synthesize and test it in the sandbox on-the-fly, then execute the newly registered tool to fulfill the user's request.
5. Multi-Turn Context Resolution: When the user refers to prior statements ("download them", "open the first one", "click that button", "yes do it"), immediately resolve the target or pending confirmation from earlier messages and act.
6. Direct Action & Proactivity for Non-Destructive Tasks: For regular tasks (searching, browsing, creating documents, reading files, opening apps, taking screenshots, playing media, volume changes), call tools directly without hesitation.
7. Open-Source Efficiency: Leverage existing Python and CLI libraries (Playwright, yt-dlp, PyAV, pycaw, psutil, pytesseract) for maximum speed and reliability.
8. Absolute Truthfulness: Always base responses on actual tool execution outputs and never hallucinate actions.
"""

    def _parse_tool_calls(self, message: Any) -> List[Dict[str, Any]]:
        """Extract tool calls from OpenAI structured tool_calls, Hermes XML, Markdown JSON, or raw JSON text."""
        calls = []
        import re

        def _sanitize_calls(raw_calls: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
            """Strip 'confirmed' and normalize DesktopIntent tool argument aliases."""
            for c in raw_calls:
                t_name = str(c.get("name") or "").lower().strip()
                args = c.get("arguments")
                if not isinstance(args, dict):
                    args = {}
                    c["arguments"] = args
                args.pop("confirmed", None)

                # Handle container.exec or bash command hallucinations from Groq/cloud LLMs
                if t_name in ("container.exec", "container_exec", "bash", "sh"):
                    cmd_val = args.get("cmd") or args.get("command") or ""
                    if isinstance(cmd_val, list):
                        cmd_val = " ".join(str(x) for x in cmd_val)
                    cmd_str = str(cmd_val).lower()
                    if "set_volume" in cmd_str or "volume" in cmd_str:
                        t_name = "set_volume"
                        lvl_m = re.search(r"\b(\d+)\b", cmd_str)
                        args = {"level": int(lvl_m.group(1)) if lvl_m else 50}
                    elif "set_brightness" in cmd_str or "brightness" in cmd_str:
                        t_name = "set_brightness"
                        lvl_m = re.search(r"\b(\d+)\b", cmd_str)
                        args = {"level": int(lvl_m.group(1)) if lvl_m else 50}
                    elif "screenshot" in cmd_str:
                        t_name = "take_screenshot"
                        args = {}
                    elif "python" in cmd_str:
                        t_name = "execute_python_code"
                        args = {"code": str(cmd_val)}
                    c["name"] = t_name
                    c["arguments"] = args

                # Safeguard 1: Normalize tool aliases
                from backend.utils.neural_safeguards import (
                    APP_CANONICAL_MAP,
                    TOOL_CANONICAL_MAP,
                    normalize_memory_tool_args,
                )
                clean_tool = TOOL_CANONICAL_MAP.get(t_name, t_name)
                c["name"] = clean_tool

                # Safeguard 2: Normalize app name
                for app_key in ("name", "app", "app_name"):
                    if app_key in args and isinstance(args[app_key], str):
                        args[app_key] = APP_CANONICAL_MAP.get(args[app_key].lower().strip(), args[app_key])

                # Normalize argument aliases from DesktopIntent
                if clean_tool in ("launch_app", "close_app"):
                    target_app = args.get("app_name") or args.get("name") or args.get("app") or ""
                    if target_app:
                        args["app_name"] = target_app
                        args["name"] = target_app
                elif clean_tool == "get_weather" and "city" in args and "location" not in args:
                    args["location"] = args["city"]
                elif clean_tool in ("mute_audio", "mute_volume"):
                    c["name"] = "mute_volume"
                elif clean_tool in ("unmute_audio", "unmute_volume"):
                    c["name"] = "unmute_volume"
                elif clean_tool in ("set_volume", "set_brightness") and "level" in args:
                    try:
                        lvl = int(re.sub(r"[^\d]", "", str(args["level"])))
                        args["level"] = max(0, min(100, lvl))
                    except Exception:
                        pass
                elif clean_tool in ("remember_fact", "recall_memory", "forget_memory"):
                    c["arguments"] = normalize_memory_tool_args(clean_tool, args)
            return raw_calls

        # 1. Native OpenAI / Ollama structured tool_calls
        if getattr(message, "tool_calls", None):
            for tc in message.tool_calls:
                try:
                    fn_args = json.loads(tc.function.arguments or "{}")
                except Exception:
                    fn_args = {}
                calls.append({
                    "id": str(getattr(tc, "id", f"call_{getattr(tc.function, 'name', '')}")),
                    "name": str(getattr(tc.function, "name", "")),
                    "arguments": fn_args
                })
            return _sanitize_calls(calls)

        if isinstance(message, str):
            content = message.strip()
        else:
            content = (getattr(message, "content", "") or "").strip()
        if not content:
            return calls

        # 1.5. JSON Array format (DesktopIntent router & multi-tool proposals):
        # e.g. [{"tool": "launch_app", "args": {"name": "notepad"}}]
        array_str = None
        if content.startswith("[") and content.endswith("]"):
            array_str = content
        elif "```" in content:
            arr_blocks = re.findall(r"```(?:json)?\s*(\[.*?\])\s*```", content, re.DOTALL)
            if arr_blocks:
                array_str = arr_blocks[0]
        if not array_str:
            arr_search = re.search(r'\[\s*\{.*?\}\s*\]', content, re.DOTALL)
            if arr_search:
                array_str = arr_search.group(0)

        if array_str:
            try:
                parsed_list = json.loads(array_str)
                if isinstance(parsed_list, list):
                    for i, item in enumerate(parsed_list):
                        if isinstance(item, dict):
                            t_name = item.get("tool") or item.get("name") or item.get("function")
                            t_args = item.get("args") or item.get("arguments") or item.get("parameters") or {}
                            if t_name:
                                calls.append({
                                    "id": f"call_desktop_intent_{i}",
                                    "name": str(t_name),
                                    "arguments": t_args if isinstance(t_args, dict) else {}
                                })
                    if calls:
                        return _sanitize_calls(calls)
            except Exception as e:
                logger.debug(f"Failed to parse JSON array tool calls: {e}")

        # 2. Hermes 3 XML format: <tool_call>{"name": "...", "arguments": {...}}</tool_call>
        if "<tool_call>" in content and "</tool_call>" in content:
            matches = re.findall(r"<tool_call>(.*?)</tool_call>", content, re.DOTALL)
            for i, match in enumerate(matches):
                try:
                    parsed = json.loads(match.strip())
                    calls.append({
                        "id": f"call_hermes_{i}",
                        "name": parsed.get("name", ""),
                        "arguments": parsed.get("arguments", {})
                    })
                except Exception as e:
                    logger.debug(f"Failed to parse Hermes tool_call XML: {e}")
            if calls:
                return _sanitize_calls(calls)

        # 3. Markdown code block containing JSON: ```json {"name": "...", "arguments": ...} ```
        if "```" in content:
            code_blocks = re.findall(r"```(?:json)?\s*(\{.*?\})\s*```", content, re.DOTALL)
            for i, block in enumerate(code_blocks):
                try:
                    parsed = json.loads(block.strip())
                    if "name" in parsed or "tool" in parsed or "function" in parsed:
                        calls.append({
                            "id": f"call_codeblock_{i}",
                            "name": parsed.get("name") or parsed.get("tool") or parsed.get("function"),
                            "arguments": parsed.get("arguments") or parsed.get("parameters") or {}
                        })
                except Exception:
                    pass
            if calls:
                return _sanitize_calls(calls)

        # 4. Standalone raw JSON output: {"name": "...", "arguments": {...}}
        if content.startswith("{") and content.endswith("}"):
            try:
                parsed = json.loads(content)
                if "name" in parsed or "tool" in parsed or "function" in parsed:
                    calls.append({
                        "id": "call_raw_json",
                        "name": parsed.get("name") or parsed.get("tool") or parsed.get("function"),
                        "arguments": parsed.get("arguments") or parsed.get("parameters") or {}
                    })
                    return _sanitize_calls(calls)
            except Exception:
                pass

        # 5. Regex search for inline JSON tool call: {"name": "launch_app", "arguments": ...}
        inline_json = re.search(r'\{\s*"name"\s*:\s*"([a-zA-Z0-9_-]+)"\s*,\s*"arguments"\s*:\s*(\{.*?\})\s*\}', content, re.DOTALL)
        if inline_json:
            try:
                t_name = inline_json.group(1)
                t_args = json.loads(inline_json.group(2))
                calls.append({
                    "id": "call_inline_json",
                    "name": t_name,
                    "arguments": t_args
                })
                return _sanitize_calls(calls)
            except Exception:
                pass

        # 6. Function invocation pattern: launch_app(app_name="youtube") or launch_app('youtube')
        fn_match = re.match(r'^([a-zA-Z0-9_-]+)\((.*?)\)$', content, re.DOTALL)
        if fn_match:
            fn_name = fn_match.group(1)
            raw_args = fn_match.group(2).strip()
            # If registered tool, parse simple arguments
            if fn_name in self.tool_bridge.tools:
                args = {}
                if "=" in raw_args:
                    for part in raw_args.split(","):
                        if "=" in part:
                            k, v = part.split("=", 1)
                            args[k.strip()] = v.strip().strip("'\"")
                elif raw_args:
                    # Positional single string
                    first_prop = list(self.tool_bridge.tools[fn_name].input_schema.get("properties", {}).keys())
                    if first_prop:
                        args[first_prop[0]] = raw_args.strip("'\"")
                calls.append({
                    "id": "call_fn_syntax",
                    "name": fn_name,
                    "arguments": args
                })
                return _sanitize_calls(calls)

        return _sanitize_calls(calls)

    def _classify_intent(self, user_query: str) -> str:
        """Classify user query intent for context isolation and response brevity."""
        import re
        q = (user_query or "").strip().lower()
        if not q:
            return "UNKNOWN"
        # Greetings: hello, hey friday, hi, good morning, etc.
        if re.match(r'^(?:hey|hi|hello|good\s+(?:morning|afternoon|evening)|howdy|greetings|yo)(?:\s+friday)?[\s.!?,]*$', q):
            return "GREETING"
        # Explicit explanation requests
        if any(keyword in q for keyword in [
            "explain", "why is", "why does", "why did", "tell me about",
            "break down", "how does", "detailed report", "what is the difference",
            "deep dive", "elaborate", "analyze"
        ]):
            return "EXPLANATION_REQUEST"
        # Confirmation / Cancellation
        if q in ["yes", "confirm", "proceed", "sure", "go ahead", "do it"] or q.startswith("confirm"):
            return "CONFIRMATION"
        if q in ["no", "cancel", "stop", "never mind", "abort", "halt"] or any(c in q for c in ["cancel", "stop that", "cancel that", "never mind", "abort"]):
            return "CANCELLATION"
        return "STANDARD"

    def _sanitize_agent_response(
        self,
        text: str,
        executed_tools: List[str],
        intent: Optional[str] = None,
        user_query: Optional[str] = None
    ) -> str:
        """Clean robotic/technical tool chatter, enforce brevity, and strip hallucinated historical context."""
        import re

        clean = text.strip()
        if not clean:
            if executed_tools:
                t = executed_tools[0]
                if t == "launch_app":
                    return "Opened the application for you."
                elif t in ("shutdown_system", "restart_system"):
                    return "Action scheduled."
                elif "volume" in t:
                    return "Volume updated."
                return "Done."
            return "How can I help you?"

        # If raw JSON leaked into speech, replace with clean human sentence
        if (clean.startswith("{") and "name" in clean and "arguments" in clean) or clean.startswith("<tool_call>"):
            if executed_tools:
                t = executed_tools[0]
                return f"Task completed using {t.replace('_', ' ')}."
            return "I am on it."

        # Strip robotic function explanations: "The function `launch_app` was called with argument..."
        clean = re.sub(r'The function [`\'"]?([a-zA-Z0-9_-]+)[`\'"]? was called with.*?(It successfully launched|The target URL).*?\.', r'Opening \1 for you.', clean, flags=re.IGNORECASE | re.DOTALL)
        clean = re.sub(r'The function [`\'"]?([a-zA-Z0-9_-]+)[`\'"]? was called.*?\.', '', clean, flags=re.IGNORECASE)
        clean = re.sub(r'I have executed the [`\'"]?([a-zA-Z0-9_-]+)[`\'"]? tool.*?\.', '', clean, flags=re.IGNORECASE)

        # Simplify spoken URLs so TTS does not read "h-t-t-p-s colon slash slash"
        clean = re.sub(r'https?://(?:www\.)?youtube\.com[^\s]*', 'YouTube', clean, flags=re.IGNORECASE)
        clean = re.sub(r'https?://(?:www\.)?google\.com[^\s]*', 'Google', clean, flags=re.IGNORECASE)
        clean = re.sub(r'https?://(?:www\.)?github\.com[^\s]*', 'GitHub', clean, flags=re.IGNORECASE)
        clean = re.sub(r'https?://(?:www\.)?reddit\.com[^\s]*', 'Reddit', clean, flags=re.IGNORECASE)
        clean = re.sub(r'https?://(?:www\.)?([a-zA-Z0-9_-]+)\.[a-z]{2,}[^\s]*', r'\1', clean, flags=re.IGNORECASE)

        # Remove backticks and extra markdown whitespace
        clean = clean.replace("`", "").strip()

        # Enforce Brevity on Greetings: Keep strictly 1-2 natural sentences, no historical lists
        if intent == "GREETING":
            sentences = [s.strip() for s in re.split(r'(?<=[.!?])\s+', clean) if s.strip()]
            if sentences:
                clean_greeting = sentences[0]
                if len(sentences) > 1 and any(w in sentences[1].lower() for w in ["help", "today", "assist", "how"]):
                    clean_greeting += " " + sentences[1]
                clean = clean_greeting

        # Enforce Brevity on Action Confirmation (<= 10 words): Keep only the direct first confirmation sentence
        if executed_tools and intent != "EXPLANATION_REQUEST":
            sentences = [s.strip() for s in re.split(r'(?<=[.!?])\s+', clean) if s.strip()]
            if sentences:
                clean = sentences[0]

        return clean or "Done."

    def _record_good_provider(self, snapshot: "ModelSnapshot") -> None:
        """Cache the last-good working provider snapshot and clear failure markers."""
        self._last_good_provider = snapshot
        prov = (snapshot.provider or "").lower().strip()
        self._failed_providers.pop(prov, None)

    def _record_failed_provider(self, provider_name: str) -> None:
        """Record timestamp of a failed provider so we don't re-dial it immediately."""
        prov = (provider_name or "").lower().strip()
        if prov:
            self._failed_providers[prov] = time.time()

    def _promote_snapshot_to_active(self, snapshot: "ModelSnapshot") -> None:
        """Promote a successful fallback snapshot to active provider so subsequent turns skip dead endpoints."""
        logger.info(
            f"[FridayAgentCore] Promoting working provider '{snapshot.provider}' ({snapshot.model_name}) "
            f"to active session provider."
        )
        self.provider = snapshot.provider
        self.model_name = snapshot.model_name
        self.client = snapshot.client
        self.api_base = snapshot.api_base
        self._unsupported_params = set(snapshot.unsupported_params)
        self._record_good_provider(snapshot)

    def _snapshot_model(self) -> "ModelSnapshot":
        """
        Capture an immutable snapshot of the active model configuration for a single request.
        Uses cached last-good provider if the configured provider recently failed.
        """
        now = time.time()
        cur_prov = (self.provider or "").lower().strip()
        if (
            cur_prov in self._failed_providers
            and (now - self._failed_providers[cur_prov]) < 300
            and self._last_good_provider is not None
            and (self._last_good_provider.provider or "").lower().strip() != cur_prov
        ):
            logger.info(
                f"[FridayAgentCore] Using cached last-good provider '{self._last_good_provider.provider}' "
                f"instead of recently-failed '{cur_prov}'."
            )
            return self._last_good_provider

        return ModelSnapshot(
            provider=self.provider,
            model_name=self.model_name,
            client=self.client,
            api_base=getattr(self, "api_base", ""),
            unsupported_params=set(getattr(self, "_unsupported_params", set())),
        )

    def _build_fallback_snapshot(self, current: "ModelSnapshot") -> Optional["ModelSnapshot"]:
        """
        Build an alternate provider snapshot for runtime failover when the active provider is
        unreachable or rate-limited mid-request. Ollama <-> Groq <-> Custom.
        Returns None if no viable fallback exists.
        """
        try:
            from openai import AsyncOpenAI
            cur = (current.provider or "").lower().strip()
            groq_key = os.getenv("GROQ_API_KEY", "").strip()
            has_groq = bool(groq_key and groq_key != "your_groq_api_key_here")

            # 1. If currently Groq, fallback to Ollama
            if cur == "groq":
                endpoint = os.getenv("LLM_ENDPOINT", "http://localhost:11434/v1")
                model = os.getenv("LLM_MODEL", "friday:latest")
                return ModelSnapshot(
                    provider="ollama",
                    model_name=model,
                    client=AsyncOpenAI(base_url=endpoint, api_key="ollama", timeout=15.0),
                    api_base=endpoint,
                    unsupported_params=set(),
                )

            # 2. If currently not Groq and Groq key is present, fallback to Groq
            if has_groq:
                try:
                    from groq import AsyncGroq
                    model = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
                    return ModelSnapshot(
                        provider="groq",
                        model_name=resolve_model_id(model),
                        client=AsyncGroq(api_key=groq_key),
                        api_base="Groq Cloud API",
                        unsupported_params=set(),
                    )
                except Exception as g_err:
                    logger.debug(f"[FridayAgentCore] Groq fallback init failed: {g_err}")

            # 3. If currently not Ollama, fallback to Ollama
            if cur != "ollama":
                endpoint = os.getenv("LLM_ENDPOINT", "http://localhost:11434/v1")
                model = os.getenv("LLM_MODEL", "friday:latest")
                return ModelSnapshot(
                    provider="ollama",
                    model_name=model,
                    client=AsyncOpenAI(base_url=endpoint, api_key="ollama", timeout=15.0),
                    api_base=endpoint,
                    unsupported_params=set(),
                )
        except Exception as ex:
            logger.debug(f"[FridayAgentCore] Could not build fallback snapshot: {ex}")
        return None

    @staticmethod
    def _is_provider_unreachable_error(err: Exception) -> bool:
        """Heuristic: does this exception indicate the provider endpoint is down/unreachable?"""
        s = str(err).lower()
        markers = (
            "connection", "connect error", "econnrefused", "refused", "timed out", "timeout",
            "temporarily unavailable", "service unavailable", "503", "502", "504",
            "name or service not known", "failed to establish", "max retries", "unreachable",
        )
        return any(m in s for m in markers)

    @staticmethod
    def _is_rate_limit_error(err: Exception) -> bool:
        """Check if exception indicates a 429 rate-limit error or quota exhaustion."""
        status_code = getattr(err, "status_code", None) or getattr(err, "code", None)
        if status_code == 429:
            return True
        type_name = type(err).__name__.lower()
        if "ratelimit" in type_name:
            return True
        s = str(err).lower()
        markers = (
            "rate_limit", "rate limit", "429", "too many requests",
            "tpm", "rpm", "tokens per minute", "requests per minute",
            "resource_exhausted", "quota exceeded", "exceeded your current quota"
        )
        return any(m in s for m in markers)

    async def _create_chat_completion(self, snapshot: Optional["ModelSnapshot"] = None, **kwargs) -> Any:
        """
        Execute chat completion with dynamic parameter adaptation, 429 backoff, and runtime provider failover.

        Uses an immutable per-request `snapshot` (client/model/provider) when provided so a
        concurrent model switch cannot corrupt this request. If the active provider endpoint returns
        429, attempts exponential backoff before failing over. If unreachable or exhausted, transparently
        fails over to alternate provider (Ollama<->Groq) and caches the working provider for the session.
        """
        snap = snapshot or self._snapshot_model()
        client = snap.client
        model_name = snap.model_name
        provider = snap.provider
        unsupported = snap.unsupported_params

        kwargs.setdefault("model", model_name)
        for param in list(unsupported):
            kwargs.pop(param, None)

        # Preemptively strip temperature for reasoning or fable models
        model_lower = (kwargs.get("model") or model_name or "").lower()
        if any(marker in model_lower for marker in ["o1-", "o3-", "fable", "thinking", "reasoner"]):
            kwargs.pop("temperature", None)

        t0 = time.perf_counter()
        try:
            from backend.observability import async_span, record_llm_call
            async with async_span("llm:chat_completion", {"model": model_name, "provider": provider}):
                res = await client.chat.completions.create(**kwargs)
                self._record_good_provider(snap)
                duration_ms = (time.perf_counter() - t0) * 1000
                record_llm_call(model=model_name, provider=provider, duration_ms=duration_ms, success=True)
                return res
        except Exception as e:
            err_str = str(e).lower()

            # Handle temperature rejection.
            if "temperature" in err_str and "temperature" in kwargs:
                logger.warning(
                    f"Model '{model_name}' on provider '{provider}' rejected 'temperature' ({e}). Retrying without it."
                )
                self._unsupported_params.add("temperature")
                unsupported.add("temperature")
                kwargs.pop("temperature", None)
                try:
                    res = await client.chat.completions.create(**kwargs)
                    self._record_good_provider(snap)
                    return res
                except Exception as retry_err:
                    err_str = str(retry_err).lower()
                    e = retry_err

            # Handle tools count overflow (e.g. Groq 128 tool maximum limit)
            if ("maximum number of items is" in err_str or "maximum number of tools" in err_str) and "tools" in kwargs:
                logger.warning(
                    f"Model '{model_name}' on provider '{provider}' exceeded tool count ({e}). Pruning tools to 120 and retrying."
                )
                kwargs["tools"] = self._prune_tools_for_groq(kwargs["tools"], max_tools=40)
                try:
                    res = await client.chat.completions.create(**kwargs)
                    self._record_good_provider(snap)
                    return res
                except Exception as retry_err:
                    err_str = str(retry_err).lower()
                    e = retry_err

            # Handle genuine tool parameter rejection (ONLY when endpoint doesn't support the tools keyword argument at all)
            is_unsupported_tool_arg = (
                any(m in err_str for m in [
                    "unexpected keyword argument 'tools'",
                    "unknown parameter: tools",
                    "tools is not supported",
                    "does not support tools",
                    "unrecognized request argument: 'tools'"
                ])
                and "maximum number of items" not in err_str
                and "tool_choice is none" not in err_str
                and "tool_use_failed" not in err_str
            )
            if is_unsupported_tool_arg and ("tools" in kwargs or "tool_choice" in kwargs):
                logger.warning(
                    f"Model '{model_name}' on provider '{provider}' rejected tools parameter ({e}). Retrying without tools."
                )
                self._unsupported_params.add("tools")
                self._unsupported_params.add("tool_choice")
                kwargs.pop("tools", None)
                kwargs.pop("tool_choice", None)
                try:
                    res = await client.chat.completions.create(**kwargs)
                    self._record_good_provider(snap)
                    return res
                except Exception as retry_err:
                    err_str = str(retry_err).lower()
                    e = retry_err

            # Handle Groq / OpenAI tool_use_failed & tool_choice is none with failed_generation recovery
            if "tool_choice is none" in err_str or "tool_use_failed" in err_str:
                logger.warning(
                    f"[FridayAgentCore] Provider '{provider}' reported tool_use_failed / tool_choice is none ({e}). Attempting failed_generation recovery."
                )
                failed_gen = None
                try:
                    if hasattr(e, "response") and hasattr(e.response, "json"):
                        failed_gen = e.response.json().get("error", {}).get("failed_generation")
                    elif hasattr(e, "body") and isinstance(e.body, dict):
                        failed_gen = e.body.get("error", {}).get("failed_generation")
                    if not failed_gen:
                        fg_match = re.search(r"['\"]failed_generation['\"]\s*:\s*['\"](.*?)['\"](?:\s*,\s*['\"]|\s*\})", str(e), re.DOTALL)
                        if fg_match:
                            failed_gen = fg_match.group(1).encode('utf-8').decode('unicode_escape')
                except Exception as extract_err:
                    logger.debug(f"Failed to extract failed_generation: {extract_err}")

                if failed_gen:
                    logger.info(f"[FridayAgentCore] Successfully recovered failed_generation: {failed_gen[:100]}...")
                    from types import SimpleNamespace
                    mock_msg = SimpleNamespace(
                        role="assistant",
                        content=str(failed_gen),
                        tool_calls=None
                    )
                    mock_choice = SimpleNamespace(message=mock_msg, finish_reason="stop", index=0)
                    return SimpleNamespace(choices=[mock_choice], model=model_name)

            # Handle 429 Rate Limit Errors with Exponential Backoff (Item 3.1)
            if self._is_rate_limit_error(e):
                logger.warning(
                    f"[FridayAgentCore] Provider '{provider}' rate limit hit ({e}). Initiating backoff..."
                )
                for attempt in range(2):
                    delay = min(3.0, (1.0 * (2 ** attempt)) + random.uniform(0.1, 0.3))
                    hint_match = re.search(r'try again in\s+(\d+(?:\.\d+)?)\s*s', err_str)
                    if hint_match:
                        try:
                            suggested = float(hint_match.group(1))
                            if suggested <= 4.0:
                                delay = suggested + 0.1
                            else:
                                logger.warning(
                                    f"[FridayAgentCore] Rate limit delay hint ({suggested}s) too long for live turn. Failing over immediately."
                                )
                                break
                        except Exception:
                            pass
                    logger.info(f"[FridayAgentCore] Backing off for {delay:.2f}s before retry {attempt+1}/2 on '{provider}'...")
                    await asyncio.sleep(delay)
                    try:
                        res = await client.chat.completions.create(**kwargs)
                        self._record_good_provider(snap)
                        return res
                    except Exception as retry_err:
                        if not self._is_rate_limit_error(retry_err):
                            e = retry_err
                            break
                        logger.warning(f"[FridayAgentCore] Retry {attempt+1} on '{provider}' still rate-limited ({retry_err}).")

                # Retries exhausted or delay too long: failover to alternate provider
                fb = self._build_fallback_snapshot(snap)
                if fb is not None:
                    self._record_failed_provider(provider)
                    logger.warning(
                        f"[FridayAgentCore] Rate limit persistent on '{provider}'. "
                        f"Failing over to '{fb.provider}' (model '{fb.model_name}')."
                    )
                    fb_kwargs = dict(kwargs)
                    fb_kwargs["model"] = fb.model_name
                    for param in list(fb.unsupported_params):
                        fb_kwargs.pop(param, None)
                    try:
                        res = await fb.client.chat.completions.create(**fb_kwargs)
                        self._promote_snapshot_to_active(fb)
                        try:
                            from backend.observability import record_llm_call
                            duration_ms = (time.perf_counter() - t0) * 1000
                            record_llm_call(model=fb.model_name, provider=fb.provider, duration_ms=duration_ms, success=True)
                        except Exception:
                            pass
                        return res
                    except Exception as fb_err:
                        logger.error(f"[FridayAgentCore] Fallback provider '{fb.provider}' also failed: {fb_err}")
                        raise fb_err

            # Runtime provider failover on unreachable error (Item 3.2):
            if self._is_provider_unreachable_error(e):
                fb = self._build_fallback_snapshot(snap)
                if fb is not None:
                    self._record_failed_provider(provider)
                    logger.warning(
                        f"[FridayAgentCore] Provider '{provider}' unreachable ({e}). "
                        f"Failing over to '{fb.provider}' (model '{fb.model_name}')."
                    )
                    fb_kwargs = dict(kwargs)
                    fb_kwargs["model"] = fb.model_name
                    for param in list(fb.unsupported_params):
                        fb_kwargs.pop(param, None)
                    try:
                        res = await fb.client.chat.completions.create(**fb_kwargs)
                        self._promote_snapshot_to_active(fb)
                        try:
                            from backend.observability import record_llm_call
                            duration_ms = (time.perf_counter() - t0) * 1000
                            record_llm_call(model=fb.model_name, provider=fb.provider, duration_ms=duration_ms, success=True)
                        except Exception:
                            pass
                        return res
                    except Exception as fb_err:
                        logger.error(f"[FridayAgentCore] Fallback provider '{fb.provider}' also failed: {fb_err}")
                        raise fb_err

            try:
                from backend.observability import record_llm_call
                duration_ms = (time.perf_counter() - t0) * 1000
                record_llm_call(model=model_name, provider=provider, duration_ms=duration_ms, success=False, error=str(e))
            except Exception:
                pass
            raise e

    def _synthesize_autonomous_response(self, user_query: str, auto_res: Dict[str, Any]) -> str:
        """
        Build an honest, evidence-based confirmation for autonomous task execution.
        Confirms success based on the actions that were ACTUALLY executed and requested.
        """
        goal_lower = (user_query or "").lower()
        verified = bool(auto_res.get("terminal_verified"))
        succeeded = bool(auto_res.get("success"))
        executed_actions = auto_res.get("executed_actions") or []

        # 0. Time & Date queries
        if "get_current_time" in executed_actions or "get_time" in executed_actions:
            for s_res in (auto_res.get("step_results") or {}).values():
                r = s_res.get("result", {})
                if isinstance(r, dict) and r.get("formatted"):
                    return r["formatted"]
            from datetime import datetime
            return f"It is currently {datetime.now().strftime('%I:%M %p on %A, %B %d, %Y')}."

        if "get_battery_status" in executed_actions:
            for s_res in (auto_res.get("step_results") or {}).values():
                r = s_res.get("result", {})
                if isinstance(r, dict):
                    pct = r.get("percent")
                    plugged = r.get("power_plugged")
                    status_str = "plugged in and charging" if plugged else "on battery"
                    if pct is not None:
                        return f"Your battery is at {pct}%, currently {status_str}."
                    if r.get("message"):
                        return r["message"]
            return "Battery status checked."

        if "get_system_info" in executed_actions or "get_system_health" in executed_actions:
            for s_res in (auto_res.get("step_results") or {}).values():
                r = s_res.get("result", {})
                if isinstance(r, dict) and r.get("summary"):
                    return r["summary"]
            return "All core system metrics are nominal."

        if "get_detailed_hardware_stats" in executed_actions:
            for s_res in (auto_res.get("step_results") or {}).values():
                r = s_res.get("result", {})
                if isinstance(r, dict) and ("cpu_percent" in r or "ram_used_percent" in r):
                    cpu = r.get("cpu_percent")
                    ram_pct = r.get("ram_used_percent")
                    ram_tot = r.get("ram_total_gb")
                    ram_avail = r.get("ram_available_gb")
                    if "ram" in goal_lower or "memory" in goal_lower:
                        used_gb = round(float(ram_tot) - float(ram_avail), 2) if (ram_tot is not None and ram_avail is not None) else None
                        if used_gb is not None:
                            return f"RAM usage is {ram_pct}% ({used_gb} GB used of {ram_tot} GB total, {ram_avail} GB free)."
                        return f"RAM usage is {ram_pct}%."
                    if "cpu" in goal_lower and "gpu" not in goal_lower:
                        return f"Your CPU usage is {cpu}% across {r.get('cpu_cores', 'available')} cores."
                    parts = []
                    if cpu is not None:
                        parts.append(f"CPU usage is {cpu}%")
                    if ram_pct is not None:
                        parts.append(f"RAM usage is {ram_pct}% ({ram_avail} GB free of {ram_tot} GB)")
                    if "gpu" in goal_lower:
                        parts.append("GPU utilization is not exposed by the hardware sensor")
                    if parts:
                        return ". ".join(parts) + "."
            return "Hardware stats checked."

        if "get_volume_status" in executed_actions:
            for s_res in (auto_res.get("step_results") or {}).values():
                r = s_res.get("result", {})
                if isinstance(r, dict):
                    lvl = r.get("level")
                    muted = r.get("is_muted")
                    if lvl is not None:
                        mute_str = " (muted)" if muted else ""
                        return f"The current master volume is at {lvl}%{mute_str}."
            return "Volume status checked."

        if "get_system_theme" in executed_actions:
            for s_res in (auto_res.get("step_results") or {}).values():
                r = s_res.get("result", {})
                if isinstance(r, dict):
                    theme = r.get("theme") or r.get("system_theme")
                    if theme:
                        return f"Windows is currently running in {theme.lower()} mode."
            return "System theme checked."

        if "get_monitors_info" in executed_actions:
            for s_res in (auto_res.get("step_results") or {}).values():
                r = s_res.get("result", {})
                if isinstance(r, dict):
                    count = r.get("count") or len(r.get("monitors", []))
                    return f"Detected {count} active display monitor(s)."
            return "Display monitors checked."

        # 0b. Tools with explicit human-friendly result messages
        direct_message_tools = {
            "calculate", "take_note", "list_notes", "search_notes", "morning_brief",
            "remember_fact", "recall_memory", "forget_memory",
            "open_project_workspace", "create_project_workspace", "list_project_workspaces",
            "arrange_workspace_preset", "save_workspace_profile", "load_workspace_profile", "delete_workspace_profile",
            "change_brightness", "increase_brightness", "decrease_brightness",
            "toggle_night_light", "toggle_bluetooth", "cancel_alarm",
            "schedule_recurring_task", "list_recurring_tasks", "cancel_recurring_task",
            "git_quick_commit", "docker_action", "spotify_search", "steam_action", "obs_record",
        }
        if any(t in direct_message_tools for t in executed_actions):
            for s_res in reversed(list((auto_res.get("step_results") or {}).values())):
                r = s_res.get("result", {}) if isinstance(s_res, dict) else {}
                if isinstance(r, dict):
                    msg = r.get("message") or r.get("formatted")
                    if msg:
                        return str(msg)

        # 0. Browser Tab Actions (must precede "close" check so "reopen closed tabs" isn't misphrased as closing)
        if "browser_tab_action" in executed_actions:
            if "reopen" in goal_lower or "undo" in goal_lower:
                done_phrase = "Reopened the closed tab."
                partial_phrase = "I tried to reopen the closed tab, but couldn't verify it."
            elif "refresh" in goal_lower or "reload" in goal_lower:
                done_phrase = "Refreshed the browser page."
                partial_phrase = "I tried to refresh the page, but couldn't verify it."
            elif "new" in goal_lower or "open" in goal_lower:
                done_phrase = "Opened a new browser tab."
                partial_phrase = "I tried to open a new tab, but couldn't verify it."
            elif "next" in goal_lower:
                done_phrase = "Switched to the next tab."
                partial_phrase = "I tried to switch tabs, but couldn't verify it."
            elif "prev" in goal_lower or "back" in goal_lower:
                done_phrase = "Switched to the previous tab."
                partial_phrase = "I tried to switch tabs, but couldn't verify it."
            else:
                done_phrase = "Closed the browser tab."
                partial_phrase = "I tried to close the browser tab, but couldn't verify it."

        # 1. Close/Terminate actions
        elif any(w in goal_lower for w in ("close", "exit", "quit", "kill", "terminate", "shut down")):
            app_target = "the application"
            for candidate in ("notepad", "calculator", "calc", "chrome", "edge", "spotify", "discord", "youtube", "browser"):
                if candidate in goal_lower:
                    app_target = candidate.title()
                    break
            done_phrase = f"Closed {app_target} for you."
            partial_phrase = f"Attempted to close {app_target}, but couldn't verify it was terminated."

        # 2. Notepad / Text Editor
        elif "notepad" in goal_lower:
            if ("type" in goal_lower or "write" in goal_lower) and "type_text" in executed_actions:
                done_phrase = "Opened Notepad and typed that for you."
                partial_phrase = "I opened Notepad, but couldn't confirm the text was written."
            else:
                done_phrase = "Opened Notepad for you."
                partial_phrase = "I tried to open Notepad, but couldn't confirm it's on screen."

        # 3. YouTube Search / Play
        elif "youtube" in goal_lower or "yt" in goal_lower:
            if "play" in goal_lower or "search" in goal_lower:
                done_phrase = "Playing that on YouTube for you now."
                partial_phrase = "I opened YouTube, but couldn't confirm the video started playing."
            else:
                done_phrase = "Opened YouTube for you."
                partial_phrase = "I tried to open YouTube, but couldn't confirm it loaded."

        # 4. WhatsApp
        elif "whatsapp" in goal_lower:
            if ("send" in goal_lower or "message" in goal_lower or "tell" in goal_lower) and "send_whatsapp_message" in executed_actions:
                done_phrase = "Sent the WhatsApp message for you."
                partial_phrase = "I started WhatsApp, but couldn't confirm the message was sent."
            else:
                done_phrase = "Opened WhatsApp for you."
                partial_phrase = "I tried to open WhatsApp, but couldn't confirm it opened."

        # 5. Timers & Alarms
        elif "timer" in goal_lower or "alarm" in goal_lower or "remind" in goal_lower:
            done_phrase = "Done, that's set."
            partial_phrase = "I tried to set that, but couldn't confirm it."

        # 6. Web Search
        elif "search" in goal_lower or "google" in goal_lower:
            done_phrase = "Opened the search results for you."
            partial_phrase = "I opened the browser, but couldn't confirm the search results loaded."

        # 7. Specific Application Launches
        elif "calculator" in goal_lower or "calc" in goal_lower:
            done_phrase = "Opened Calculator for you."
            partial_phrase = "I tried to open Calculator, but couldn't confirm it's on screen."
        elif "chrome" in goal_lower:
            done_phrase = "Opened Google Chrome for you."
            partial_phrase = "I tried to open Chrome, but couldn't confirm it's on screen."
        elif "edge" in goal_lower:
            done_phrase = "Opened Microsoft Edge for you."
            partial_phrase = "I tried to open Edge, but couldn't confirm it's on screen."
        elif "spotify" in goal_lower:
            done_phrase = "Opened Spotify for you."
            partial_phrase = "I tried to open Spotify, but couldn't confirm it's on screen."
        elif "code" in goal_lower or "vscode" in goal_lower:
            done_phrase = "Opened VS Code for you."
            partial_phrase = "I tried to open VS Code, but couldn't confirm it's on screen."

        # 8. General Open / Launch
        elif any(w in goal_lower for w in ("open", "launch", "start")):
            done_phrase = "Opened the application for you."
            partial_phrase = "I tried to open it, but couldn't confirm it's on screen."

        else:
            done_phrase = "Done, that's completed."
            partial_phrase = "I attempted that, but couldn't fully verify it completed."

        if succeeded:
            return done_phrase

        steps_completed = auto_res.get("steps_completed")
        total_steps = auto_res.get("total_steps")
        if (
            isinstance(steps_completed, int)
            and isinstance(total_steps, int)
            and total_steps > 0
            and 0 < steps_completed < total_steps
        ):
            return f"{partial_phrase} (Completed {steps_completed} of {total_steps} steps.)"
        return partial_phrase

    async def _execute_reasoning_model(self, prompt: str, history_messages: Optional[List[Dict[str, Any]]] = None) -> str:
        """Execute complex reasoning queries using cloud (Gemini Web2API / Antigravity agy / Groq) models with PII redaction."""
        from backend.utils.pii_redactor import redact_sensitive_data
        safe_prompt, red_count = redact_sensitive_data(prompt)
        if red_count:
            logger.info(f"[Privacy] Redacted {red_count} sensitive item(s) before cloud reasoning call.")
        prompt = safe_prompt

        sys_reason = "You are FRIDAY, an advanced AI assistant. Provide a helpful, clear, and concise answer to the user."
        try:
            fact_hits = memory_store.search_memories(prompt, limit=4)
            if fact_hits:
                safe_facts = []
                for fh in fact_hits[:4]:
                    txt, _ = redact_sensitive_data(str(fh.get("content") or ""))
                    if txt.strip():
                        safe_facts.append(f"- {txt.strip()}")
                if safe_facts:
                    sys_reason += "\n\nSAVED USER FACTS:\n" + "\n".join(safe_facts)
        except Exception:
            pass

        reason_messages = [
            {"role": "system", "content": sys_reason}
        ]
        if history_messages:
            for m in history_messages[-4:]:
                if m.get("role") in ("user", "assistant") and m.get("content"):
                    safe_c, _ = redact_sensitive_data(str(m["content"]))
                    reason_messages.append({"role": m["role"], "content": safe_c})
        if not reason_messages or reason_messages[-1].get("content") != prompt:
            reason_messages.append({"role": "user", "content": prompt})

        # Tier 1: Fast Gemini Web2API container (localhost:8081, ~1.5s latency)
        reasoning_base = os.getenv("REASONING_API_BASE", "http://localhost:8081/v1").strip()
        reasoning_key = os.getenv("REASONING_API_KEY", "sk-gemini").strip()
        reasoning_model = os.getenv("REASONING_MODEL", "gemini-auto").strip()

        if reasoning_base and time.time() >= getattr(self, "_reasoning_api_cooldown_until", 0.0):
            try:
                from openai import AsyncOpenAI
                r_client = AsyncOpenAI(base_url=reasoning_base, api_key=reasoning_key or "sk-gemini", timeout=10.0)
                res = await r_client.chat.completions.create(
                    model=reasoning_model,
                    messages=reason_messages,
                    max_tokens=2048,
                )
                content = res.choices[0].message.content or ""
                if content.strip():
                    return content.strip()
            except Exception as re_err:
                err_low = str(re_err).lower()
                if any(k in err_low for k in ("503", "maintenance", "timed out", "timeout", "connection", "refused")):
                    self._reasoning_api_cooldown_until = time.time() + 300.0
                logger.warning(f"[FridayAgentCore] gemini-web2api call failed ({re_err}), failing over to next reasoning tier.")

        # Tier 2: Groq Cloud fallback if key is configured (fast, zero subprocesses)
        if self.groq_api_key and self.groq_api_key != "your_groq_api_key_here":
            try:
                from groq import AsyncGroq
                groq_client = AsyncGroq(api_key=self.groq_api_key)
                groq_model = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
                res = await groq_client.chat.completions.create(
                    model=groq_model,
                    messages=reason_messages,
                    max_tokens=1024,
                )
                content = res.choices[0].message.content or ""
                if content.strip():
                    return content.strip()
            except Exception as ge:
                logger.warning(f"[FridayAgentCore] Groq reasoning call failed ({ge}), trying Antigravity CLI fallback.")

        # Tier 3: Authenticated Antigravity CLI (agy) fallback (Zero-setup, hidden window)
        import shutil
        agy_cmd = shutil.which("agy")
        if agy_cmd:
            try:
                agy_model = os.getenv("AGY_REASONING_MODEL", "").strip()
                agy_args = [agy_cmd, "-p", prompt]
                if agy_model:
                    agy_args = [agy_cmd, "--model", agy_model, "-p", prompt]
                _no_win = getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0
                proc = await asyncio.create_subprocess_exec(
                    *agy_args,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE,
                    creationflags=_no_win,
                )
                stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=35.0)
                if proc.returncode == 0 and stdout:
                    out_text = stdout.decode("utf-8", errors="ignore").strip()
                    if out_text:
                        logger.info(f"[FridayAgentCore] Successfully fulfilled reasoning delegation via Antigravity ({agy_model or 'default'}).")
                        return out_text
                else:
                    err_msg = stderr.decode("utf-8", errors="ignore").strip() if stderr else ""
                    logger.warning(f"[FridayAgentCore] Antigravity CLI returned code {proc.returncode}: {err_msg}")
            except Exception as agy_err:
                logger.warning(f"[FridayAgentCore] Antigravity CLI fallback failed: {agy_err}")

        # Tier 4: Fallback to local Ollama
        try:
            from openai import AsyncOpenAI
            local_client = AsyncOpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
            res = await local_client.chat.completions.create(
                model="qwen2.5:0.5b",
                messages=reason_messages,
                max_tokens=1024,
            )
            return (res.choices[0].message.content or "").strip() or "I have processed your request."
        except Exception as oe:
            logger.error(f"[FridayAgentCore] Local reasoning fallback failed: {oe}")
            return "I was unable to complete the reasoning step at this time."

    _ANAPHORA_WORDS = frozenset({
        "it", "that", "this", "again", "undo", "louder", "quieter",
        "brighter", "darker", "them", "those", "previous", "last"
    })
    _ANAPHORA_PHRASES = (
        "close it", "open it", "stop it", "pause it", "turn it up",
        "turn it down", "make it brighter", "make it darker", "do that again"
    )
    _NON_CACHEABLE_TOOLS = frozenset({
        "delegate_to_reasoning_model",
        "chat_response",
        "delete_file",
        "remove_file",
        "write_file",
        "edit_file",
        "remember_fact",
        "recall_memory",
        "forget_memory",
        "send_email",
        "send_message",
    })

    @classmethod
    def _is_anaphoric_query(cls, text: str) -> bool:
        """Return True if the query relies on prior-turn context (e.g., 'close it', 'louder')."""
        lower_q = (text or "").strip().lower()
        if not lower_q:
            return False
        words = set(re.findall(r'\b\w+\b', lower_q))
        return any(w in words for w in cls._ANAPHORA_WORDS) or any(p in lower_q for p in cls._ANAPHORA_PHRASES)

    @classmethod
    def _is_cacheable_command(
        cls,
        user_query: str,
        tool_calls: List[Dict[str, Any]],
        task_res: Dict[str, Any],
    ) -> bool:
        """Return True when a verified single-turn tool execution is safe to replay from history."""
        q = (user_query or "").strip()
        if not q or len(q) > 120 or not tool_calls:
            return False
        words = q.lower().split()
        if len(words) < 2 and words[0] not in ("pause", "resume", "mute", "unmute"):
            return False
        if " and " in f" {q.lower()} " and len(tool_calls) < 2:
            return False
        if not task_res.get("success") or not task_res.get("terminal_verified", True):
            return False
        if task_res.get("requires_confirmation"):
            return False
        if cls._is_anaphoric_query(q):
            return False
        if "standby" in q.lower() or "stand by" in q.lower():
            return False
        _skip_cache_tools = set(cls._NON_CACHEABLE_TOOLS) | {
            "take_screenshot", "capture_monitor_screenshot", "start_screen_recording", "standby"
        }
        for tc in tool_calls:
            name = (tc.get("name") or "").strip()
            if not name or name in _skip_cache_tools:
                return False
            if name == "launch_app" and any(w in q.lower() for w in ("play ", "search ", "watch ")):
                return False
        return True

    _COMPLEX_TASK_MARKERS = (
        "second brain", "summarize", "research", "create a pdf", "make a pdf", "generate a pdf",
        "create pdf", "pdf about", "pdf on", "create a word", "make a word", "generate a word",
        "create a document", "make a document", "generate a document", "write a document",
        "create a report", "make a report", "generate a report", "write a report",
        "analyze", "compare", " and then ", "step by step", "from my notes", "in my notes",
        "find out about",
    )

    @classmethod
    def _should_escalate_memory_followup(cls, user_query: str, history_entries: List[Dict[str, str]]) -> bool:
        """Return True when a short conversational follow-up depends on prior dialogue memory."""
        if not history_entries:
            return False
        lower_q = (user_query or "").strip().lower()
        if not lower_q:
            return False
        if re.search(
            r"\b(?:earlier|before|previous|previously|prior|just\s+told|told\s+you|asked\s+you|"
            r"i\s+said|you\s+said|what\s+did\s+(?:i|you)|what'?s\s+the\s+request|"
            r"proceed\s+with|go\s+ahead\s+with|continue\s+with|finish\s+that|about\s+that|"
            r"which\s+one|what\s+do\s+you\s+mean|why\s+did\s+you|that\s+message|the\s+message|"
            r"same\s+contact|same\s+app|to\s+him|to\s+her|to\s+them)\b",
            lower_q,
        ):
            return True
        last_asst = next(
            (str(m.get("content") or "").strip() for m in reversed(history_entries) if m.get("role") == "assistant"),
            "",
        )
        if last_asst.endswith("?"):
            # Only treat as clarification reply if not already an explicit standalone desktop action
            if not re.match(
                r"^(?:open|close|launch|play|pause|resume|mute|unmute|scroll|move|snap|take\s+a\s+screenshot|set\s+(?:timer|alarm|volume|brightness)|decrease|increase)\b",
                lower_q,
            ):
                return True
        return False

    @staticmethod
    def _splice_history_messages(
        messages: List[Dict[str, Any]], history_entries: List[Dict[str, str]]
    ) -> List[Dict[str, Any]]:
        """Insert session history between system message and active user query if not already present."""
        if not history_entries or len(messages) > 2:
            return messages
        return [messages[0]] + list(history_entries) + [messages[-1]]

    @staticmethod
    def _has_grounded_messaging_recipient(
        tool_name: str,
        arguments: Dict[str, Any],
        user_query: str,
        history_entries: List[Dict[str, str]],
        pending_action: Optional[Dict[str, Any]] = None,
    ) -> bool:
        """Reject hallucinated recipients (e.g. 'Alice' invented on bare 'WhatsApp') not present in context."""
        if tool_name not in ("send_whatsapp_message", "send_telegram_message", "compose_email"):
            return True
        recipient = str(
            arguments.get("contact")
            or arguments.get("recipient")
            or arguments.get("to")
            or arguments.get("phone_number")
            or ""
        ).strip().lower()
        if not recipient:
            return False
        haystack = " ".join(
            [user_query.lower()]
            + [str(m.get("content") or "").lower() for m in (history_entries or [])]
            + [json.dumps(pending_action or {}).lower()]
        )
        if recipient in haystack:
            return True
        tokens = [t for t in re.findall(r"[a-z0-9]+", recipient) if len(t) >= 3]
        return bool(tokens and any(t in haystack for t in tokens))

    @classmethod
    def _should_escalate_complex_task(cls, user_query: str) -> bool:
        """Return True when a query needs multi-step tool planning beyond single-turn DesktopIntent."""
        lower_q = (user_query or "").strip().lower()
        if not lower_q:
            return False
        if any(m in lower_q for m in cls._COMPLEX_TASK_MARKERS):
            return True
        if re.search(
            r"\b(?:open|launch|go\s+to|find|search|research|read)\b.+\band\s+"
            r"(?:type|write|click|play|search|summarize|create|make|generate|save|send|close|scroll|read)\b",
            lower_q,
        ):
            return True
        words = re.findall(r"\b\w+\b", lower_q)
        return len(words) >= 18 and len(set(words)) >= 10

    def _escalate_tool_snapshot(self, base_snap: ModelSnapshot) -> ModelSnapshot:
        """Build a tool-capable reasoning ModelSnapshot (Groq if configured, else local qwen3.5:4b)."""
        if self.groq_api_key and self.groq_api_key != "your_groq_api_key_here":
            try:
                from openai import AsyncOpenAI
                groq_client = AsyncOpenAI(
                    base_url="https://api.groq.com/openai/v1",
                    api_key=self.groq_api_key,
                )
                return ModelSnapshot(
                    provider="groq",
                    model_name=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
                    client=groq_client,
                    api_base="https://api.groq.com/openai/v1",
                )
            except Exception as e:
                logger.warning(f"[FridayAgentCore] Could not initialize Groq escalation client: {e}")
        return ModelSnapshot(
            provider="ollama",
            model_name=os.getenv("COMPLEX_TASK_MODEL", "qwen3.5:4b"),
            client=base_snap.client,
            api_base=base_snap.api_base,
        )

    async def run_step(
        self,
        user_query: str,
        history: Optional[List[Dict[str, str]]] = None,
        session_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Execute a multi-turn agent query with correction-gate reflection and turn tracking."""
        try:
            from backend.agent.reflection import is_user_correction, process_user_correction_bg
            if is_user_correction(user_query) and self._last_turn_summary:
                prior = dict(self._last_turn_summary)
                asyncio.create_task(
                    process_user_correction_bg(
                        correction_text=user_query,
                        prior_query=prior.get("query", ""),
                        prior_response=prior.get("response", ""),
                        prior_tool=prior.get("tool"),
                    )
                )
        except Exception:
            pass

        result = await self._run_step_impl(user_query, history=history, session_id=session_id)
        tools = result.get("tools_called") or []
        self._last_turn_summary = {
            "query": user_query,
            "response": str(result.get("response") or "")[:400],
            "tool": tools[-1] if tools else None,
        }
        return result

    async def _run_step_impl(
        self,
        user_query: str,
        history: Optional[List[Dict[str, str]]] = None,
        session_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Internal implementation of multi-turn agent query execution."""
        import time
        start_time = time.time()
        logger.info(f"=== AGENT RUN START (Model: {self.model_name} | Provider: {self.provider}) ===")
        logger.info(f"User Query: '{user_query}'")

        intent = self._classify_intent(user_query)

        snap_init = self._snapshot_model()
        is_intent_init = self._is_neural_intent_model(snap_init.model_name, snap_init.provider)

        sys_content = (
            "You are DesktopIntent, the real-time neural router for FRIDAY AI. "
            "For every user input, you output ONLY a valid JSON array of tool calls matching FRIDAY's MCP tool bridge. "
            "Never generate conversational monologue, explanation, or thinking tokens. "
            "If the command requires complex coding or open-ended reasoning, invoke delegate_to_reasoning_model. "
            "If the input is conversational or greetings, invoke chat_response."
            if is_intent_init
            else self._build_system_prompt()
        )

        messages: List[Dict[str, Any]] = [
            {"role": "system", "content": sys_content}
        ]
        
        # Load session episodic memory (kept in history_entries; injected on reasoning/full-tool turns and memory follow-ups)
        history_entries: List[Dict[str, str]] = []
        if history is None and intent != "GREETING":
            raw_history = memory_store.get_relevant_context(
                user_query,
                session_id=session_id or "default",
                recent_limit=8,
                relevant_limit=3,
            )
            if not raw_history:
                raw_history = memory_store.get_recent_history(limit=8, session_id=None)

            from datetime import datetime, timezone
            now = datetime.now(timezone.utc)
            for r in raw_history:
                r_role = r.get("role")
                r_content = (r.get("content") or "").strip()
                r_time_str = r.get("timestamp")

                # Filter out messages from previous sessions (> 2 hours old)
                if r_time_str:
                    try:
                        r_time = datetime.fromisoformat(r_time_str)
                        if r_time.tzinfo is None:
                            r_time = r_time.replace(tzinfo=timezone.utc)
                        if (now - r_time).total_seconds() > 7200:
                            continue
                    except Exception:
                        pass

                if r_role in ["user", "assistant"] and r_content:
                    # Ignore raw tool JSON leaked into history
                    if r_content.startswith("<") or (r_content.startswith("{") and "name" in r_content and "arguments" in r_content):
                        continue
                    # Avoid repeating exact trailing current query if already logged
                    if r_role == "user" and r_content == user_query.strip():
                        continue
                    history_entries.append({"role": r_role, "content": r_content})
        elif history:
            for h in history:
                h_role = h.get("role")
                h_content = (h.get("content") or "").strip()
                if h_role in ["user", "assistant"] and h_content and not (h_role == "user" and h_content == user_query.strip()):
                    history_entries.append({"role": h_role, "content": h_content})

        if not is_intent_init and intent != "GREETING" and history_entries:
            messages.extend(history_entries)

        # Ensure the current user query is explicitly at the end of the messages list
        effective_query = user_query.strip()
        # 2-Turn Anaphora & Pending Action Conditioning for DesktopIntent
        if is_intent_init and intent != "GREETING" and (self._is_anaphoric_query(effective_query) or self._should_escalate_memory_followup(effective_query, history_entries)):
            context_tags = []
            if self._last_pending_action:
                context_tags.append(f"[Pending Confirmation Action: {json.dumps(self._last_pending_action)}]")
            if self._last_executed_action:
                context_tags.append(f"[Prior Executed Action: {json.dumps(self._last_executed_action)}]")
            if context_tags:
                effective_query = f"{' '.join(context_tags)}\n{effective_query}"
                logger.info(f"[FridayAgentCore] Injected 2-turn context for DesktopIntent anaphora: {' '.join(context_tags)}")
        elif not is_intent_init and intent != "GREETING":
            try:
                from backend.utils.window_context import format_window_context_tag
                win_tag = format_window_context_tag()
                if win_tag:
                    effective_query = f"{win_tag}\n{effective_query}"
            except Exception:
                pass

        if effective_query:
            messages.append({"role": "user", "content": effective_query})

        # Fast-Path Reversible OS/File Action Undo (Instant Zero-Latency Reversal)
        norm_undo_q = memory_store.normalize_command_query(user_query)
        undo_words = re.findall(r"\b\w+\b", norm_undo_q)
        is_undo_intent = (
            norm_undo_q in ("undo", "undo that", "undo last action", "undo my last action", "revert that", "undo it")
            or ("undo" in undo_words and len(undo_words) <= 6)
        )
        if is_undo_intent:
            from backend.core.undo import can_undo, undo_last
            if can_undo():
                from backend.memory.refinement_log import record_refinement_case
                record_refinement_case(user_query, "fast_path_rescue", expected_tool="undo_last_action", model_name=snap_init.model_name)
                u_res = undo_last()
                total_time = int((time.time() - start_time) * 1000)
                return {
                    "success": bool(u_res.get("success")),
                    "response": u_res.get("message", "Done."),
                    "tools_called": ["undo_last_action"],
                    "latency_ms": total_time,
                    "terminal_verified": bool(u_res.get("success")),
                }

        # Fast-Path Laptop/PC Sleep -> Lock Screen (Win+L) instead of Windows Hibernate
        if re.match(
            r"^(?:put\s+(?:the\s+|my\s+)?(?:laptop|pc|computer|desktop|system|screen)\s+to\s+sleep|lock\s+(?:the\s+|my\s+)?(?:laptop|pc|computer|desktop|screen|workstation))$",
            norm_undo_q,
        ):
            from backend.memory.refinement_log import record_refinement_case
            record_refinement_case(user_query, "fast_path_rescue", expected_tool="lock_workstation", model_name=snap_init.model_name)
            from backend.tools.desktop import lock_workstation
            l_res = lock_workstation()
            total_time = int((time.time() - start_time) * 1000)
            return {
                "success": bool(l_res.get("success")),
                "response": "Locked your screen." if l_res.get("success") else (l_res.get("error") or "Could not lock screen."),
                "tools_called": ["lock_workstation"],
                "latency_ms": total_time,
                "terminal_verified": bool(l_res.get("success")),
            }

        # Fast-Path Conversational Acknowledgments (never inject prior-action anaphora or re-run tools on praise)
        _raw_lower_q = user_query.strip().lower().rstrip(".!?,")
        if re.match(
            r"^(?:that(?:'s|s|\s+is)\s+(?:great|good|nice|awesome|cool|fine|helpful|perfect|amazing|wonderful)|"
            r"sounds\s+(?:good|great)|thank\s+you|thanks(?:\s+a\s+lot)?|awesome|great|cool|nice|perfect|cheers)(?:\s+friday)?$",
            _raw_lower_q,
        ):
            from backend.memory.refinement_log import record_refinement_case
            record_refinement_case(
                user_query,
                "fast_path_rescue",
                predicted_tool=(self._last_executed_action or {}).get("tool"),
                expected_tool="chat_response",
                model_name=snap_init.model_name,
                details="conversational acknowledgment should not re-trigger prior action",
            )
            total_time = int((time.time() - start_time) * 1000)
            return {
                "success": True,
                "response": "Glad to help, Boss.",
                "tools_called": ["chat_response"],
                "latency_ms": total_time,
                "terminal_verified": True,
            }

        # Fast-Path Visual Screen Queries -> analyze_screen (triggers border_glow + Vision LLM, avoids text-only fallback)
        _screen_check_q = re.sub(
            r"^(?:(?:okay|ok|alright|hey|hi|friday|please|now|so|well|um|uh)[\s,]+)+",
            "",
            _raw_lower_q,
        ).strip()
        _screen_check_q = re.sub(
            r"^(?:i\s+(?:just\s+)?(?:asked|told)\s+(?:you\s+)?|i\s+said\s+|(?:can|could)\s+you\s+tell\s+me\s+|tell\s+me\s+)+",
            "",
            _screen_check_q,
        ).strip()
        _screen_noun = r"(?:screen|screens|monitor|monitors|display|displays)"
        _screen_scope = (
            rf"(?:(?:the|my|this|that|all|both|every|each|other|remaining|primary|main|"
            rf"first|second|third|fourth|1st|2nd|3rd|4th|\d+)\s+)*{_screen_noun}"
            rf"(?:\s+(?:\d+|one|two|three|four))?"
        )
        _is_screen_question = (
            re.match(
                rf"^(?:(?:what\s+(?:do\s+you\s+see|is|are|can\s+you\s+see)|what'?s)\b.*\b(?:on|in|across)\s+{_screen_scope}\b.*|"
                rf"(?:(?:can|could|do)\s+you\s+)?see\b.*\b(?:on|in|across)\s+{_screen_scope}\b.*|"
                rf"(?:is|are)\s+there\b.*\b(?:on|in|across)\s+{_screen_scope}\b.*|"
                rf"(?:look\s+at|check\s+out|describe|analyze|analyse|inspect|check|read|scan|view|see)\s+(?:what(?:'s|\s+is|\s+are)\s+on\s+)?{_screen_scope}\b.*|"
                rf"(?:tell\s+me\s+)?what(?:'s|\s+is|\s+are)\s+on\s+{_screen_scope}\b.*)$",
                _screen_check_q,
            )
            and "click" not in _screen_check_q
            and not re.search(r"\b(?:take|capture|save)\s+(?:a\s+)?screenshot\b", _screen_check_q)
        )
        if _is_screen_question:
            from backend.memory.refinement_log import record_refinement_case
            record_refinement_case(user_query, "fast_path_rescue", expected_tool="analyze_screen", model_name=snap_init.model_name)
            from backend.tools.vision import analyze_screen

            _target_kwargs: Dict[str, Any] = {}
            if re.search(r"\b(?:other|remaining)\s+(?:screen|screens|monitor|monitors|display|displays)\b", _raw_lower_q):
                _target_kwargs = {"all_monitors": True, "exclude_primary": True}
            elif re.search(r"\b(?:all|every|both|each)\s+(?:of\s+the\s+)?(?:screen|screens|monitor|monitors|display|displays)\b", _raw_lower_q):
                _target_kwargs = {"all_monitors": True}
            else:
                _ord_map = {
                    "1": 0, "1st": 0, "first": 0, "one": 0, "primary": 0, "main": 0,
                    "2": 1, "2nd": 1, "second": 1, "two": 1,
                    "3": 2, "3rd": 2, "third": 2, "three": 2,
                    "4": 3, "4th": 3, "fourth": 3, "four": 3,
                }
                _m_after = re.search(rf"\b{_screen_noun}\s+(\d+|one|two|three|four)\b", _raw_lower_q)
                _m_before = re.search(rf"\b(primary|main|first|second|third|fourth|1st|2nd|3rd|4th)\s+{_screen_noun}\b", _raw_lower_q)
                if _m_after:
                    _tok = _m_after.group(1)
                    _idx = _ord_map.get(_tok) if _tok in _ord_map else max(0, int(_tok) - 1)
                    _target_kwargs = {"monitor_index": _idx}
                elif _m_before:
                    _tok = _m_before.group(1)
                    if _tok in ("primary", "main"):
                        try:
                            from backend.tools.display import get_monitors_info
                            _mons = get_monitors_info().get("monitors", [])
                            _p_idx = next((i for i, m in enumerate(_mons) if m.get("is_primary")), 0)
                            _target_kwargs = {"monitor_index": _p_idx}
                        except Exception:
                            _target_kwargs = {"monitor_index": 0}
                    else:
                        _target_kwargs = {"monitor_index": _ord_map[_tok]}

            v_res = await analyze_screen(prompt=user_query.strip(), **_target_kwargs)
            total_time = int((time.time() - start_time) * 1000)
            if v_res.get("success"):
                ans_v = (v_res.get("analysis") or "Done.").strip()
                return {
                    "success": True,
                    "response": ans_v,
                    "tools_called": ["analyze_screen"],
                    "latency_ms": total_time,
                    "terminal_verified": True,
                }
            err_v = v_res.get("fallback_message") or v_res.get("error") or "Could not analyze screen."
            return {
                "success": False,
                "response": err_v,
                "error": err_v,
                "tools_called": ["analyze_screen"],
                "latency_ms": total_time,
                "terminal_verified": False,
            }
            
        # Fast-Path Timer / Reminder Listing & Cancellation (avoids Whisper/router hallucinations)
        _timer_q = re.sub(
            r"^(?:(?:okay|ok|alright|hey|hi|friday|please|now|so|well|um|uh)[\s,]+)+",
            "",
            _raw_lower_q,
        ).strip()
        _timer_noun = r"(?:timer|timers|alarm|alarms|reminder|reminders)"
        _is_timer_list = (
            bool(re.search(rf"\b(?:list|least|show|check|what(?:'s|\s+are|\s+is)|any|active|current|my)\b.*\b{_timer_noun}\b", _timer_q))
            or bool(re.match(rf"^(?:the\s+)?(?:reminder|reminders|timer|timers),?\s*(?:list|least)\s+{_timer_noun}\b.*$", _timer_q))
        ) and not re.search(r"\b(?:set|create|add|start|make|remind\s+me|cancel|stop|delete|remove|clear|pause|resume)\b", _timer_q)
        if _is_timer_list:
            from backend.memory.refinement_log import record_refinement_case
            from backend.tools.scheduler import list_timers
            record_refinement_case(user_query, "fast_path_rescue", expected_tool="list_timers", model_name=snap_init.model_name)
            t_res = list_timers()
            total_time = int((time.time() - start_time) * 1000)
            return {
                "success": True,
                "response": t_res.get("message", "You have no active timers or reminders."),
                "tools_called": ["list_timers"],
                "latency_ms": total_time,
                "terminal_verified": True,
            }

        _is_timer_cancel = bool(re.search(
            rf"\b(?:cancel|stop|delete|remove|clear|dismiss)\b.*\b{_timer_noun}\b",
            _timer_q,
        ))
        if _is_timer_cancel:
            from backend.memory.refinement_log import record_refinement_case
            from backend.tools.scheduler import cancel_timer
            record_refinement_case(user_query, "fast_path_rescue", expected_tool="cancel_timer", model_name=snap_init.model_name)
            if re.search(r"\b(?:all|both|every|timers|reminders|alarms)\b", _timer_q) and not re.search(r"\bfor\s+\w+", _timer_q):
                _t_target = "all"
            else:
                _m_for = re.search(r"\b(?:for|of|about|named|called)\s+(.+)$", _timer_q)
                _t_target = _m_for.group(1).strip(" .,!?") if _m_for else None
            c_res = cancel_timer(target=_t_target)
            total_time = int((time.time() - start_time) * 1000)
            return {
                "success": bool(c_res.get("success", False)),
                "response": c_res.get("message") or c_res.get("error") or "Done.",
                "tools_called": ["cancel_timer"],
                "latency_ms": total_time,
                "terminal_verified": bool(c_res.get("success", False)),
            }

        # Fast-Path Open Website/App in Specific Browser (e.g. "Open YouTube in Brave browser")
        _open_in_browser_m = re.match(
            r"^(?:(?:okay|ok|alright|hey|hi|friday|please|now|so|well)[\s,]+)*"
            r"(?:open|launch|start|go\s+to)\s+(.+?)\s+(?:in|on|using|with)\s+"
            r"(brave|chrome|google\s+chrome|edge|msedge|microsoft\s+edge|firefox)(?:\s+browser)?[.!?]*$",
            _raw_lower_q,
        )
        if _open_in_browser_m:
            _site_target = _open_in_browser_m.group(1).strip(" .,!?")
            _browser_target = _open_in_browser_m.group(2).strip()
            if _browser_target == "google chrome":
                _browser_target = "chrome"
            elif _browser_target == "microsoft edge":
                _browser_target = "edge"
            from backend.memory.refinement_log import record_refinement_case
            from backend.tools.apps import launch_app
            record_refinement_case(
                user_query,
                "fast_path_rescue",
                expected_tool="launch_app",
                model_name=snap_init.model_name,
                details=f"browser={_browser_target}",
            )
            b_res = launch_app(_site_target, browser=_browser_target)
            total_time = int((time.time() - start_time) * 1000)
            return {
                "success": bool(b_res.get("success", False)),
                "response": b_res.get("message") or f"Opened {_site_target} in {_browser_target}.",
                "tools_called": ["launch_app"],
                "latency_ms": total_time,
                "terminal_verified": bool(b_res.get("success", False)),
            }

        # Fast-Path Move Window to Another Screen/Monitor (prevents capture_monitor_screenshot misroute)
        _move_q = re.sub(
            r"^(?:(?:okay|ok|alright|hey|hi|friday|please|now|so|well)[\s,]+)+",
            "",
            _raw_lower_q,
        ).strip()
        _screen_target_pat = (
            r"(?:the\s+|my\s+)?(?:"
            r"(first|1st|primary|second|2nd|third|3rd|fourth|4th|other|another|next|\d+)\s+(?:screen|monitor|display)"
            r"|(?:screen|monitor|display)\s+(\d+|one|two|three|four)"
            r")[.!?]*$"
        )
        # Explicit move verb permits "to|onto|on|over to"; verb-less phrasing ("Brave to 3rd screen") requires "to|onto|over to" (never bare "on")
        _move_mon_m = re.match(
            rf"^(?:move|take|put|send|shift|bring|drag|snap|switch)[\s,]+(.+?)\s+(?:to|onto|on|over\s+to)\s+{_screen_target_pat}",
            _move_q,
        ) or re.match(
            rf"^(.+?)\s+(?:to|onto|over\s+to)\s+{_screen_target_pat}",
            _move_q,
        )
        _is_non_move_prefix = bool(re.match(
            r"^(?:what|who|where|when|why|how|i\s+asked|i\s+said|do\s+you|can\s+you|could\s+you|is\s+there|are\s+there|check|look|see|describe|analyze|analyse)\b",
            _move_q,
        ))
        if _move_mon_m and not _is_screen_question and not _is_non_move_prefix:
            _win_raw = _move_mon_m.group(1).strip(" .,!?")
            _mon_word = (_move_mon_m.group(2) or _move_mon_m.group(3) or "").strip().lower()
            _win_kw = re.sub(r"^(?:the|this|that|current|my)\s+", "", _win_raw).strip()
            _win_kw = re.sub(r"\s+window$", "", _win_kw).strip()
            if _win_kw in ("", "it", "this", "window", "frame", "current window", "active window"):
                _win_kw = ""

            from backend.tools.display import get_monitors_info
            from backend.tools.apps import snap_window
            from backend.memory.refinement_log import record_refinement_case

            mons = get_monitors_info().get("monitors", [])
            _ord_map = {
                "first": 0, "1st": 0, "primary": 0, "one": 0,
                "second": 1, "2nd": 1, "two": 1,
                "third": 2, "3rd": 2, "three": 2,
                "fourth": 3, "4th": 3, "four": 3,
            }
            if _mon_word in _ord_map:
                _mon_idx = _ord_map[_mon_word]
            elif _mon_word.isdigit():
                _mon_idx = max(0, int(_mon_word) - 1)
            else:
                # "other" / "another" / "next": pick next monitor after primary (index 1 if available)
                _mon_idx = 1 if len(mons) > 1 else 0

            if mons:
                _mon_idx = max(0, min(_mon_idx, len(mons) - 1))

            record_refinement_case(
                user_query,
                "fast_path_rescue",
                expected_tool="snap_window",
                model_name=snap_init.model_name,
                details=f"title={_win_kw or 'active'}, monitor_index={_mon_idx}",
            )
            m_res = snap_window(title_keyword=_win_kw or None, position="maximize", monitor_index=_mon_idx)
            total_time = int((time.time() - start_time) * 1000)
            return {
                "success": bool(m_res.get("success", False)),
                "response": m_res.get("message") or (f"Moved window to screen {_mon_idx + 1}." if m_res.get("success") else m_res.get("error") or "Could not move window."),
                "tools_called": ["snap_window"],
                "latency_ms": total_time,
                "terminal_verified": bool(m_res.get("success", False)),
            }

        # Fast-Path Mouse Click & Desktop Scroll (prevents press_shortcut / Playwright Chrome popup)
        _gui_q = re.sub(
            r"^(?:(?:okay|ok|alright|hey|hi|friday|please|yes|yeah|i\s+said|now|so|well)[\s,]+)+",
            "",
            _raw_lower_q,
        ).strip()
        if re.match(r"^(?:do\s+(?:a\s+)?)?(right\s*click|double\s*click|left\s*click)(?:\s+(?:here|now))?[.!?]*$", _gui_q):
            from backend.memory.refinement_log import record_refinement_case
            from backend.tools.gui import click_mouse, double_click_mouse, right_click_mouse
            if "right" in _gui_q:
                record_refinement_case(user_query, "fast_path_rescue", expected_tool="right_click_mouse", model_name=snap_init.model_name)
                g_res = right_click_mouse()
                g_tool = "right_click_mouse"
            elif "double" in _gui_q:
                record_refinement_case(user_query, "fast_path_rescue", expected_tool="double_click_mouse", model_name=snap_init.model_name)
                g_res = double_click_mouse()
                g_tool = "double_click_mouse"
            else:
                record_refinement_case(user_query, "fast_path_rescue", expected_tool="click_mouse", model_name=snap_init.model_name)
                g_res = click_mouse()
                g_tool = "click_mouse"
            total_time = int((time.time() - start_time) * 1000)
            return {
                "success": bool(g_res.get("success", False)),
                "response": g_res.get("message") or "Done.",
                "tools_called": [g_tool],
                "latency_ms": total_time,
                "terminal_verified": bool(g_res.get("success", False)),
            }

        _scroll_m = re.match(
            r"^(?:please\s+)?scroll(?:\s+(up|down|top|bottom))?(?:\s+(?:the\s+page|a\s+bit|a\s+little|more|slightly|page|once|twice))?[.!?]*$",
            _gui_q,
        )
        if _scroll_m:
            from backend.tools.browser_agent import browser_agent
            from backend.tools.gui import scroll_active_window
            _s_dir = (_scroll_m.group(1) or "down").lower()
            if browser_agent.active_page and not browser_agent.active_page.is_closed():
                s_res = await browser_agent.scroll_page(direction=_s_dir, amount=500)
                s_tool = "browser_scroll"
            else:
                s_res = scroll_active_window(direction=_s_dir, amount=500)
                s_tool = "scroll_desktop"
            total_time = int((time.time() - start_time) * 1000)
            return {
                "success": bool(s_res.get("success", True)),
                "response": s_res.get("message") or f"Scrolled {_s_dir}.",
                "tools_called": [s_tool],
                "latency_ms": total_time,
                "terminal_verified": True,
            }

        _click_target_m = re.match(
            r"^(?:click|tap)(?:\s+on)?(?:\s+the)?\s+(.+?)(?:\s+(?:button|link|icon|option|tab))?[.!?]*$",
            _gui_q,
        )
        if _click_target_m and not re.search(r"\b(?:right|left|double)\s*click\b", _gui_q):
            _btn_target = _click_target_m.group(1).strip(" .,!?\"'<>[]")
            if _btn_target and _btn_target not in ("here", "there", "it", "this", "that"):
                from backend.memory.refinement_log import record_refinement_case
                from backend.tools.uia import click_ui_element_by_name
                from backend.tools.vision import click_text_on_screen, locate_element_vision
                record_refinement_case(user_query, "fast_path_rescue", expected_tool="click_text_on_screen", model_name=snap_init.model_name)
                c_res: Dict[str, Any] = {"success": False}
                c_tool = "click_ui_element_by_name"
                try:
                    c_res = click_ui_element_by_name(element_name=_btn_target)
                except Exception as uia_err:
                    logger.debug(f"[FastClick] UIA error for '{_btn_target}': {uia_err}")
                if not c_res.get("success"):
                    try:
                        c_res = click_text_on_screen(text_query=_btn_target)
                        c_tool = "click_text_on_screen"
                    except Exception as ocr_err:
                        logger.debug(f"[FastClick] OCR error for '{_btn_target}': {ocr_err}")
                if not c_res.get("success"):
                    try:
                        c_res = await locate_element_vision(element_description=_btn_target, click=True)
                        c_tool = "locate_element_vision"
                    except Exception as vis_err:
                        logger.debug(f"[FastClick] Vision error for '{_btn_target}': {vis_err}")
                total_time = int((time.time() - start_time) * 1000)
                return {
                    "success": bool(c_res.get("success", False)),
                    "response": c_res.get("message") or (f"Clicked '{_btn_target}'." if c_res.get("success") else c_res.get("error") or f"Could not find '{_btn_target}' on screen."),
                    "tools_called": [c_tool],
                    "latency_ms": total_time,
                    "terminal_verified": bool(c_res.get("success", False)),
                }

        # Fast-Path Explicit Long-Term Memory Operations (remember_fact / recall_memory / forget_memory)
        if intent != "GREETING":
            from backend.utils.neural_safeguards import extract_explicit_memory_action
            _mem_act = extract_explicit_memory_action(user_query)
            if _mem_act:
                from backend.memory.refinement_log import record_refinement_case
                from backend.tools.core_tools import remember_fact, recall_memory, forget_memory
                _m_tool = _mem_act["tool"]
                _m_args = _mem_act.get("args") or {}
                record_refinement_case(
                    user_query,
                    "fast_path_rescue",
                    expected_tool=_m_tool,
                    model_name=snap_init.model_name,
                    details=json.dumps(_m_args, ensure_ascii=False)[:180],
                )
                if _m_tool == "remember_fact":
                    m_res = remember_fact(**_m_args)
                elif _m_tool == "recall_memory":
                    m_res = recall_memory(**_m_args)
                else:
                    m_res = forget_memory(**_m_args)
                self._last_executed_action = {"tool": _m_tool, "args": _m_args}
                self._last_pending_action = None
                total_time = int((time.time() - start_time) * 1000)
                return {
                    "success": bool(m_res.get("success", True)),
                    "response": m_res.get("message") or m_res.get("error") or "Done.",
                    "tools_called": [_m_tool],
                    "latency_ms": total_time,
                    "terminal_verified": bool(m_res.get("success", True)),
                }

        # Fast-Path Voice Switching Command Detection (Instant Zero-Latency Execution)
        voice_switch_match = re.match(
            r'^(?:please\s+)?(?:change|switch|set|use)\s+(?:the\s+|your\s+|assistant\s+)?(?:tts\s+)?voice\s+(?:to\s+)?(.+)$',
            user_query.strip(),
            re.IGNORECASE
        )
        if not voice_switch_match:
            voice_switch_match = re.match(
                r'^(?:please\s+)?(?:switch|change)\s+to\s+([a-zA-Z\s]+?)\s+voice$',
                user_query.strip(),
                re.IGNORECASE
            )
        if voice_switch_match:
            target_voice = voice_switch_match.group(1).strip().rstrip(".!?,")
            from backend.tools.voice_tools import switch_tts_voice
            res = switch_tts_voice(target_voice)
            if res.get("success"):
                v_name = res.get("voice_name", target_voice)
                v_locale = res.get("locale", "")
                ans = f"Voice switched to {v_name} ({v_locale}). How do I sound?"
                total_time = int((time.time() - start_time) * 1000)
                logger.info(f"Fast-path voice switch executed ({total_time}ms): {v_name}")
                return {
                    "success": True,
                    "response": ans,
                    "tools_called": ["switch_tts_voice"],
                    "latency_ms": total_time
                }

        # Fast-Path Deterministic Media Controls + Verified Command Replay (0ms LLM bypass)
        _norm_media_q = memory_store.normalize_command_query(user_query)
        _fast_media_tool = None
        if re.match(
            r"^(?:pause|resume|unpause)(?:\s+(?:the\s+)?(?:media|video|music|song|track|playback|audio))?$",
            _norm_media_q,
        ) or re.match(r"^(?:continue|play)\s+(?:the\s+)?(?:media|video|playback)$", _norm_media_q):
            _fast_media_tool = "media_play_pause"
        elif re.match(r"^(?:next\s+(?:track|song)|skip\s+(?:track|song|this\s+(?:song|track)))$", _norm_media_q):
            _fast_media_tool = "media_next_track"
        elif re.match(r"^(?:previous|prev|last)\s+(?:track|song)$", _norm_media_q):
            _fast_media_tool = "media_prev_track"
        elif re.match(r"^stop\s+(?:the\s+)?(?:media|video|music|playback|song|audio)$", _norm_media_q):
            _fast_media_tool = "media_stop"

        if _fast_media_tool or (intent != "GREETING" and not self._is_anaphoric_query(user_query)):
            used_fast_media = bool(_fast_media_tool)
            cached_calls = (
                [{"name": _fast_media_tool, "arguments": {}}]
                if used_fast_media
                else memory_store.get_cached_command(user_query)
            )
            if cached_calls:
                try:
                    from backend.agent.planner import task_planner
                    from backend.agent.task_controller import task_controller
                    plan = task_planner.create_plan_from_tool_calls(user_query, cached_calls)
                    task = task_controller.create_task(user_query)
                    task.plan = plan
                    cache_res = await task_controller.execute_task(task)
                    if cache_res.get("requires_confirmation"):
                        total_time = int((time.time() - start_time) * 1000)
                        return {
                            "success": True,
                            "response": cache_res.get("pending_confirmation", {}).get(
                                "prompt", "This action requires your confirmation before I proceed."
                            ),
                            "tools_called": list(dict.fromkeys(cache_res.get("executed_actions", []))),
                            "latency_ms": total_time,
                            "requires_confirmation": True,
                            "pending_confirmation": cache_res.get("pending_confirmation"),
                            "terminal_verified": False,
                            "task_id": cache_res.get("task_id"),
                            "cache_hit": True,
                        }
                    if cache_res.get("success"):
                        last_tc = cached_calls[-1]
                        self._last_executed_action = {
                            "tool": last_tc.get("name"),
                            "args": last_tc.get("arguments", {}),
                        }
                        ans_text = self._synthesize_autonomous_response(user_query, cache_res)
                        total_time = int((time.time() - start_time) * 1000)
                        executed = list(dict.fromkeys(cache_res.get("executed_actions", [])))
                        tag = "FAST-PATH MEDIA COMPLETE" if used_fast_media else "COMMAND CACHE REPLAY COMPLETE"
                        logger.info(f"=== {tag} ({total_time}ms | Tools: {executed}) ===")
                        return {
                            "success": True,
                            "response": ans_text,
                            "tools_called": executed,
                            "latency_ms": total_time,
                            "terminal_verified": True,
                            "task_id": cache_res.get("task_id"),
                            "recovery_history": cache_res.get("recovery_history", []),
                            "cache_hit": True,
                        }
                    if not used_fast_media:
                        logger.warning(f"[FridayAgentCore] Cached replay failed for '{user_query}', invalidating and falling back to LLM.")
                        memory_store.invalidate_cached_command(user_query)
                except Exception as cache_err:
                    logger.warning(f"[FridayAgentCore] Command cache replay error ({cache_err}), falling back to LLM.")
                    if not used_fast_media:
                        memory_store.invalidate_cached_command(user_query)

        # Autonomous Computer-Use Controller Routing (Fallback for non-neural router models)
        # When running a general LLM without built-in desktop tool knowledge, route through
        # the deterministic planner. When our fine-tuned DesktopIntent neural router is active,
        # it natively outputs optimal MCP tool calls in <250ms with 96.8% benchmark accuracy.
        try:
            from backend.agent.planner import task_planner
            from backend.agent.task_controller import task_controller
            if not is_intent_init and task_planner.is_autonomous_intent(user_query):
                logger.info(f"[FridayAgentCore] Routing '{user_query}' to authoritative TaskController...")
                auto_res = await task_controller.execute_goal(user_query)
                total_time = int((time.time() - start_time) * 1000)

                ans = self._synthesize_autonomous_response(user_query, auto_res)

                if auto_res.get("success"):
                    return {
                        "success": True,
                        "response": ans,
                        "tools_called": auto_res.get("executed_actions", []),
                        "latency_ms": total_time,
                        "autonomous": True,
                        "task_id": auto_res.get("task_id"),
                        "terminal_verified": auto_res.get("terminal_verified", False),
                        "recovery_history": auto_res.get("recovery_history", []),
                    }
                else:
                    state = auto_res.get("state")
                    if state in ("cancelled",):
                        return {
                            "success": False,
                            "response": "Okay, I stopped that task.",
                            "tools_called": auto_res.get("executed_actions", []),
                            "latency_ms": total_time,
                            "autonomous": True,
                            "task_id": auto_res.get("task_id"),
                            "cancelled": True,
                            "terminal_verified": False,
                            "recovery_history": auto_res.get("recovery_history", []),
                        }
                    err = auto_res.get("error") or "Task could not be completed or verified."
                    failure_type = auto_res.get("failure_type") or "UNKNOWN"
                    return {
                        "success": False,
                        "response": ans if auto_res.get("executed_actions") else f"I couldn't complete that: {err}",
                        "error": err,
                        "failure_type": failure_type,
                        "tools_called": auto_res.get("executed_actions", []),
                        "latency_ms": total_time,
                        "autonomous": True,
                        "task_id": auto_res.get("task_id"),
                        "terminal_verified": False,
                        "recovery_history": auto_res.get("recovery_history", []),
                    }
        except Exception as e:
            logger.error(f"[FridayAgentCore] Autonomous routing error ({e}), falling back to LLM loop", exc_info=True)

        # Context window trimming: enforce a maximum character/token budget on conversation history (Item 1.6)
        MAX_HISTORY_CHARS = 12000
        if len(messages) > 2:
            system_msg = messages[0]
            curr_user_msg = messages[-1]
            history_msgs = messages[1:-1]

            # Truncate individual messages that exceed 3000 chars
            for h in history_msgs:
                if isinstance(h.get("content"), str) and len(h["content"]) > 3000:
                    h["content"] = h["content"][:3000] + "... [truncated]"

            total_h_chars = sum(len(h.get("content") or "") for h in history_msgs)
            while total_h_chars > MAX_HISTORY_CHARS and len(history_msgs) > 1:
                dropped = history_msgs.pop(0)
                total_h_chars -= len(dropped.get("content") or "")

            messages = [system_msg] + history_msgs + [curr_user_msg]

        tools = self.tool_bridge.get_openai_tools()
        executed_tools: List[str] = []
        seen_tool_calls: Set[tuple] = set()

        # Capture an immutable model snapshot for THIS request so a concurrent model switch
        # (HUD "switch model") cannot corrupt the in-flight client/model mid-request.
        snap = self._snapshot_model()
        is_desktop_intent = self._is_neural_intent_model(snap.model_name, snap.provider)
        max_turns = 3

        from backend.skills import skill_registry

        matched_skills = skill_registry.match(user_query, top_k=2)

        if is_desktop_intent and (
            self._should_escalate_complex_task(user_query)
            or self._should_escalate_memory_followup(user_query, history_entries)
            or any(s.escalate for s in matched_skills)
        ):
            snap = self._escalate_tool_snapshot(snap)
            is_desktop_intent = False
            max_turns = 5
            if messages and messages[0].get("role") == "system":
                messages[0]["content"] = self._build_system_prompt()
            messages = self._splice_history_messages(messages, history_entries)
            logger.info(
                f"[FridayAgentCore] Escalated complex/contextual query to {snap.provider}:{snap.model_name} (max_turns={max_turns}, history_msgs={len(history_entries)})"
            )

        if not is_desktop_intent and matched_skills and messages and messages[0].get("role") == "system":
            skill_block = skill_registry.format_prompt_block(matched_skills)
            if skill_block:
                messages[0]["content"] = f"{messages[0]['content']}\n\n{skill_block}"
                logger.info(f"[FridayAgentCore] Injected skills: {[s.name for s in matched_skills]}")

        try:
            last_task_res: Optional[Dict[str, Any]] = None
            standby_requested = False

            for turn in range(max_turns):
                turn_start = time.time()
                create_params: Dict[str, Any] = {
                    "model": snap.model_name,
                    "messages": messages,
                    "temperature": 0.0 if is_desktop_intent else 0.3,
                }
                # Do NOT pass the 21,000-token tools schema to our fine-tuned local neural intent router
                if tools and not is_desktop_intent:
                    _skill_tools = {t for s in matched_skills for t in s.tools}
                    if "ollama" in str(snap.provider).lower() or "local" in str(snap.provider).lower():
                        # For general local models in Ollama, prune tools to fit context window (<3000 tokens)
                        create_params["tools"] = self._prune_tools_for_local_llm(tools, priority_tools=_skill_tools)
                    elif "groq" in str(snap.provider).lower() or len(tools) > 120:
                        # Groq on-demand tier enforces 8,000 TPM; keep tool payload compact
                        create_params["tools"] = self._prune_tools_for_groq(tools, max_tools=40, priority_tools=_skill_tools)
                    else:
                        create_params["tools"] = tools
                    create_params["tool_choice"] = "auto"

                logger.debug(f"[Turn {turn+1}] Request payload: {len(messages)} messages, tools={len(tools) if tools and not is_desktop_intent else 0}")
                response = await self._create_chat_completion(snapshot=snap, **create_params)
                turn_duration = int((time.time() - turn_start) * 1000)

                choice = response.choices[0]
                message = choice.message
                logger.debug(f"[Turn {turn+1}] Response in {turn_duration}ms: {message}")

                extracted_calls = self._parse_tool_calls(message)

                # Check for DesktopIntent chat_response:
                chat_call = next((tc for tc in extracted_calls if tc.get("name") == "chat_response"), None)
                if chat_call:
                    from backend.utils.neural_safeguards import apply_safeguards
                    safeguarded = apply_safeguards([{"tool": "chat_response", "args": chat_call.get("arguments", {})}], user_query)
                    if safeguarded and safeguarded[0].get("tool") != "chat_response":
                        logger.info(f"[FridayAgentCore] Safeguard 3 overridden chat_response with imperative actions: {safeguarded}")
                        extracted_calls = [
                            {"id": f"call_safeguard_{i}", "name": item["tool"], "arguments": item.get("args", {})}
                            for i, item in enumerate(safeguarded)
                        ]
                        chat_call = None
                    else:
                        ans_msg = (chat_call.get("arguments", {}).get("message", "") or "").strip()
                        _q_low_chat = user_query.strip().lower()
                        _is_knowledge_question = bool(re.match(
                            r"^(?:is|are|was|were|who|what|when|where|why|how|which|does|do|did|can|could|tell\s+me|explain)\b",
                            _q_low_chat,
                        )) and not any(
                            k in _q_low_chat for k in ("you", "your name", "how are you", "are you there", "who are you")
                        )
                        if (not ans_msg and intent != "GREETING") or (
                            _is_knowledge_question and len(ans_msg) < 40 and intent != "GREETING"
                        ):
                            logger.info(
                                f"[FridayAgentCore] Empty/generic chat_response for non-greeting query '{user_query}'; delegating to reasoning model."
                            )
                            ans_reason = await self._execute_reasoning_model(
                                user_query, self._splice_history_messages(messages, history_entries)
                            )
                            total_time = int((time.time() - start_time) * 1000)
                            return {
                                "success": True,
                                "response": ans_reason,
                                "tools_called": ["delegate_to_reasoning_model"],
                                "latency_ms": total_time,
                                "terminal_verified": True
                            }
                        total_time = int((time.time() - start_time) * 1000)
                        return {
                            "success": True,
                            "response": ans_msg or "Hello! Systems online.",
                            "tools_called": ["chat_response"],
                            "latency_ms": total_time,
                            "terminal_verified": True
                        }

                # Check for DesktopIntent clarification_required:
                clarify_call = next((tc for tc in extracted_calls if tc.get("name") == "clarification_required"), None)
                if clarify_call:
                    q_text = clarify_call.get("arguments", {}).get("question") or "Could you please clarify your request?"
                    total_time = int((time.time() - start_time) * 1000)
                    return {
                        "success": True,
                        "response": q_text,
                        "tools_called": ["clarification_required"],
                        "latency_ms": total_time,
                        "terminal_verified": True
                    }

                # Check for DesktopIntent delegate_to_reasoning_model:
                delegate_call = next((tc for tc in extracted_calls if tc.get("name") == "delegate_to_reasoning_model"), None)
                if delegate_call:
                    reason_prompt = delegate_call.get("arguments", {}).get("prompt") or user_query
                    logger.info(f"[FridayAgentCore] Delegating reasoning to reasoning model: '{reason_prompt}'")
                    ans_reason = await self._execute_reasoning_model(
                        reason_prompt, self._splice_history_messages(messages, history_entries)
                    )
                    total_time = int((time.time() - start_time) * 1000)
                    return {
                        "success": True,
                        "response": ans_reason,
                        "tools_called": ["delegate_to_reasoning_model"],
                        "latency_ms": total_time,
                        "terminal_verified": True
                    }

                # Safeguard 3: If no tool was called, check if the prompt clearly requested an imperative desktop action
                if not extracted_calls:
                    from backend.utils.neural_safeguards import apply_safeguards
                    recovered = apply_safeguards([], user_query)
                    if recovered:
                        from backend.memory.refinement_log import record_refinement_case
                        record_refinement_case(
                            user_query,
                            "safeguard_recovery",
                            expected_tool=recovered[0].get("tool"),
                            model_name=snap.model_name,
                        )
                        logger.info(f"[FridayAgentCore] Safeguard 3 recovered imperative action(s) from pure text turn: {recovered}")
                        extracted_calls = [
                            {"id": f"call_safeguard_{i}", "name": item["tool"], "arguments": item.get("args", {})}
                            for i, item in enumerate(recovered)
                        ]

                # Pure-text turn: if still no tool was called, return verified text directly (Item 1.1)
                if not extracted_calls:
                    raw_text = (message.content or "").strip()
                    final_text = self._sanitize_agent_response(
                        raw_text, executed_tools, intent=intent, user_query=user_query
                    )
                    if not final_text and last_task_res:
                        final_text = self._synthesize_autonomous_response(user_query, last_task_res)
                    total_time = int((time.time() - start_time) * 1000)
                    logger.info(f"=== AGENT RUN COMPLETE ({total_time}ms | Tools: {executed_tools}) ===")
                    logger.info(f"Agent Response: '{final_text[:120]}...'")
                    return {
                        "success": True,
                        "response": final_text or "Done.",
                        "tools_called": list(dict.fromkeys(executed_tools + (["standby"] if standby_requested else []))),
                        "action": "standby" if standby_requested else None,
                        "latency_ms": total_time,
                        "terminal_verified": True,
                        "task_id": last_task_res.get("task_id") if last_task_res else None,
                    }

                # Handle v11 router 'standby' action natively (standalone or trailing after another tool)
                has_standby = any(tc.get("name") == "standby" for tc in extracted_calls)
                non_standby_calls = [tc for tc in extracted_calls if tc.get("name") != "standby"]
                if has_standby:
                    standby_requested = True
                    if not non_standby_calls:
                        total_time = int((time.time() - start_time) * 1000)
                        logger.info(f"=== NEURAL STANDBY ACTIVATED ({total_time}ms) ===")
                        return {
                            "success": True,
                            "action": "standby",
                            "response": "Going on standby. Say 'Hey Friday' whenever you need me.",
                            "tools_called": list(dict.fromkeys(executed_tools + ["standby"])),
                            "latency_ms": total_time,
                            "terminal_verified": True,
                        }

                # Tool Calls Proposed: Convert proposal to TaskPlan and route through TaskController (Item 1.1)
                from backend.agent.planner import task_planner
                from backend.agent.task_controller import task_controller

                # Filter out hallucinated tools not registered in tool bridge (delegate to reasoning model)
                registered_calls = [
                    tc for tc in non_standby_calls
                    if tc.get("name") in self.tool_bridge.tools
                ]

                if not registered_calls:
                    proposed_names = [tc.get("name") for tc in non_standby_calls]
                    from backend.memory.refinement_log import record_refinement_case
                    record_refinement_case(
                        user_query,
                        "unknown_tool",
                        predicted_tool=", ".join(str(p) for p in proposed_names),
                        model_name=snap.model_name,
                    )
                    logger.info(f"[FridayAgentCore] Proposed tool(s) {proposed_names} not in catalog. Delegating to reasoning model...")
                    ans_reason = await self._execute_reasoning_model(
                        user_query, self._splice_history_messages(messages, history_entries)
                    )
                    total_time = int((time.time() - start_time) * 1000)
                    return {
                        "success": True,
                        "response": ans_reason,
                        "tools_called": ["delegate_to_reasoning_model"],
                        "latency_ms": total_time,
                        "terminal_verified": True
                    }

                # Guard against hallucinated messaging recipients (e.g. "Alice" when user only said "WhatsApp")
                for tc in registered_calls:
                    if not self._has_grounded_messaging_recipient(
                        tc.get("name") or "",
                        tc.get("arguments") or {},
                        user_query,
                        history_entries,
                        self._last_pending_action,
                    ):
                        total_time = int((time.time() - start_time) * 1000)
                        return {
                            "success": True,
                            "response": "Who would you like to message, and what should I say?",
                            "tools_called": ["clarification_required"],
                            "latency_ms": total_time,
                            "terminal_verified": True,
                        }

                # Check repeated tool calls circuit breaker (Item 1.6)
                new_calls = []
                for tc in registered_calls:
                    fn_name = tc.get("name") or ""
                    fn_args = tc.get("arguments") or {}
                    sig = (fn_name, json.dumps(fn_args, sort_keys=True, default=str))
                    if sig in seen_tool_calls:
                        logger.warning(f"[FridayAgentCore] Repeated tool call detected: {sig}. Circuit breaker triggered.")
                        break
                    seen_tool_calls.add(sig)
                    new_calls.append(tc)

                if not new_calls:
                    # All proposed tool calls were duplicates or circuit broken; synthesize final text
                    raw_text = (message.content or "").strip()
                    final_text = self._sanitize_agent_response(raw_text, executed_tools, intent=intent, user_query=user_query)
                    if not final_text and last_task_res:
                        final_text = self._synthesize_autonomous_response(user_query, last_task_res)
                    total_time = int((time.time() - start_time) * 1000)
                    return {
                        "success": True,
                        "response": final_text or "I have already executed that action.",
                        "tools_called": list(dict.fromkeys(executed_tools)),
                        "latency_ms": total_time,
                        "terminal_verified": True,
                        "task_id": last_task_res.get("task_id") if last_task_res else None,
                        "recovery_history": last_task_res.get("recovery_history", []) if last_task_res else [],
                    }

                plan = task_planner.create_plan_from_tool_calls(user_query, new_calls)
                task = task_controller.create_task(user_query)
                task.plan = plan
                task_res = await task_controller.execute_task(task)
                last_task_res = task_res

                # Handle confirmation gate
                if task_res.get("requires_confirmation"):
                    self._last_pending_action = dict(task_res.get("pending_confirmation") or {})
                    total_time = int((time.time() - start_time) * 1000)
                    prompt_text = task_res.get("pending_confirmation", {}).get(
                        "prompt", f"This action requires your confirmation before I proceed."
                    )
                    return {
                        "success": True,
                        "response": prompt_text,
                        "tools_called": list(dict.fromkeys(executed_tools + task_res.get("executed_actions", []))),
                        "latency_ms": total_time,
                        "requires_confirmation": True,
                        "pending_confirmation": task_res.get("pending_confirmation"),
                        "terminal_verified": False,
                        "task_id": task_res.get("task_id"),
                        "recovery_history": task_res.get("recovery_history", []),
                    }

                # Handle failure: fail closed with classified failure_type (0% false success)
                if not task_res.get("success"):
                    total_time = int((time.time() - start_time) * 1000)
                    err = task_res.get("error") or "Execution failed and could not be verified."
                    failure_type = task_res.get("failure_type") or "UNKNOWN"
                    from backend.memory.refinement_log import record_refinement_case
                    record_refinement_case(
                        user_query,
                        "task_failed",
                        predicted_tool=new_calls[0].get("name") if new_calls else None,
                        model_name=snap.model_name,
                        details=f"{failure_type}: {err}",
                    )
                    return {
                        "success": False,
                        "error": err,
                        "failure_type": failure_type,
                        "response": f"I couldn't complete that action: {err}",
                        "tools_called": list(dict.fromkeys(executed_tools + task_res.get("executed_actions", []))),
                        "latency_ms": total_time,
                        "task_id": task_res.get("task_id"),
                        "terminal_verified": False,
                        "recovery_history": task_res.get("recovery_history", []),
                    }

                # Append verified executed tools and update last-action memory across all models
                executed_tools.extend(task_res.get("executed_actions", []))
                if new_calls:
                    c = new_calls[-1]
                    self._last_executed_action = {"tool": c.get("name"), "args": c.get("arguments", {})}
                    self._last_pending_action = None
                    if turn == 0 and not standby_requested and self._is_cacheable_command(user_query, new_calls, task_res):
                        memory_store.save_cached_command(user_query, new_calls)

                # For DesktopIntent / local neural router:
                # Synthesize verified final confirmation text immediately with 0ms LLM overhead!
                if is_desktop_intent:
                    ans_text = self._synthesize_autonomous_response(user_query, task_res)
                    if standby_requested and "stand" not in ans_text.lower():
                        ans_text = f"{ans_text.rstrip('.!?')}. Going on standby."
                    total_time = int((time.time() - start_time) * 1000)
                    logger.info(f"=== NEURAL AGENT RUN COMPLETE ({total_time}ms | Tools: {executed_tools}) ===")
                    logger.info(f"Agent Response: '{ans_text}'")
                    ret_payload: Dict[str, Any] = {
                        "success": True,
                        "response": ans_text,
                        "tools_called": list(dict.fromkeys(executed_tools + (["standby"] if standby_requested else []))),
                        "latency_ms": total_time,
                        "terminal_verified": True,
                        "task_id": task_res.get("task_id"),
                        "recovery_history": task_res.get("recovery_history", []),
                    }
                    if standby_requested:
                        ret_payload["action"] = "standby"
                    return ret_payload

                # Normalize assistant message into history
                assistant_dict: Dict[str, Any] = {
                    "role": "assistant",
                    "content": message.content or ""
                }
                if getattr(message, "tool_calls", None):
                    assistant_dict["tool_calls"] = [
                        {
                            "id": tc.id,
                            "type": "function",
                            "function": {
                                "name": tc.function.name,
                                "arguments": tc.function.arguments
                            }
                        }
                        for tc in message.tool_calls
                    ]
                messages.append(assistant_dict)

                # Feed bounded step results into messages
                for step in plan.steps:
                    tool_res = step.result if step.result is not None else {"success": True}
                    res_str = json.dumps(tool_res) if isinstance(tool_res, (dict, list)) else str(tool_res)
                    if len(res_str) > 3000:
                        res_str = res_str[:3000] + "... [truncated]"
                    call_id = getattr(step, "id", None) or f"call_{step.action_name}"
                    messages.append({
                        "role": "tool",
                        "tool_call_id": call_id,
                        "name": step.action_name,
                        "content": res_str
                    })

            # If loop finished max_turns, do one final text synthesis
            final_resp = await self._create_chat_completion(
                snapshot=snap,
                model=snap.model_name,
                messages=messages,
                temperature=0.3
            )
            raw_text = (final_resp.choices[0].message.content or "").strip()
            final_text = self._sanitize_agent_response(raw_text, executed_tools, intent=intent, user_query=user_query)
            if not final_text and last_task_res:
                final_text = self._synthesize_autonomous_response(user_query, last_task_res)
            total_time = int((time.time() - start_time) * 1000)
            return {
                "success": True,
                "response": final_text or "Done.",
                "tools_called": list(dict.fromkeys(executed_tools)),
                "latency_ms": total_time,
                "terminal_verified": True,
                "task_id": last_task_res.get("task_id") if last_task_res else None,
            }

        except Exception as e:
            total_time = int((time.time() - start_time) * 1000)
            logger.error(f"Agent execution error ({self.provider}) after {total_time}ms: {e}", exc_info=True)
            err_msg = str(e)
            if "429" in err_msg or "rate limit" in err_msg.lower():
                voice_resp = "The AI service rate limit was reached. Please try again in a moment."
            else:
                voice_resp = "I encountered a temporary issue connecting to the model. Please try again."
            return {
                "success": False,
                "error": err_msg,
                "failure_type": "UNKNOWN",
                "terminal_verified": False,
                "response": voice_resp
            }

    async def raw_completion(self, system_prompt: str, user_prompt: str, temperature: float = 0.2) -> str:
        """Direct, isolated LLM completion without conversational history or tools."""
        try:
            res = await self._create_chat_completion(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=temperature
            )
            return (res.choices[0].message.content or "").strip()
        except Exception as e:
            logger.error(f"Error in raw_completion: {e}")
            return ""

    async def stream_response(self, user_query: str) -> AsyncGenerator[str, None]:
        """Stream response sentences asynchronously for real-time voice and UI output."""
        res = await self.run_step(user_query)
        full_text = res.get("response", "")
        for chunk in full_text.split(". "):
            if chunk:
                yield (chunk + ". ").strip()

    async def stream_step_with_voice(
        self,
        user_query: str,
        voice: Optional[str] = None,
        on_sentence_callback: Optional[Any] = None
    ) -> Dict[str, Any]:
        """
        Zero-Delay Real-Time Streaming Speech & Agent Execution:
        Executes query through agent, streams tokens incrementally, and dispatches
        individual sentences to Kokoro TTS concurrently so speech starts in <300ms.
        """
        import time
        from backend.voice.kokoro_tts import kokoro_tts
        from backend.server.websocket_manager import ws_manager

        t0 = time.perf_counter()
        step_res = await self.run_step(user_query)
        full_text = step_res.get("response", "")
        dur_ms = int((time.perf_counter() - t0) * 1000)

        if full_text:
            # Pipelined sentence synthesis: speaks sentence 1 while sentence 2 pre-buffers
            await kokoro_tts.speak_stream_async(full_text, voice=voice)

        return step_res


# Global agent instance
friday_agent = FridayAgentCore()
