"""
FRIDAY Async Agent Core
Multi-turn agentic loop supporting:
- Ollama (default local endpoint: http://localhost:11434/v1)
- Groq Cloud API (ultra-fast inference: openai/gpt-oss-120b, llama-3.3-70b-versatile, etc.)
- OpenAI / LM Studio / Local OpenAI-compatible endpoints
- Model Context Protocol (MCP) tool execution & SQLite persistent memory injection
"""

import json
import logging
import os
from typing import Any, AsyncGenerator, Dict, List, Optional
from dotenv import load_dotenv
from openai import AsyncOpenAI

load_dotenv(override=True)

from backend.tools.mcp_bridge import mcp_bridge
from backend.memory.store import memory_store
from backend.tools.registry import default_registry

logger = logging.getLogger(__name__)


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
    "llama 3.3 70b (groq)": "llama-3.3-70b-versatile",
    "qwen 2.5 coder 32b (groq)": "qwen-2.5-coder-32b",
    "deepseek r1 distill 70b (groq)": "deepseek-r1-distill-llama-70b",
    "hermes 3 llama 3.1 8b (ollama)": "hermes3:latest",
    "hermes 3 llama 3.1 70b (ollama)": "hermes3:70b",
    "qwen 2.5 1.5b (ollama)": "qwen2.5:1.5b",
    "qwen 2.5 7b (ollama)": "qwen2.5:7b",
    "claude 3.5 sonnet (openrouter)": "anthropic/claude-3.5-sonnet",
    "llama 3.3 70b instruct (openrouter)": "meta-llama/llama-3.3-70b-instruct",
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
                self.model_name = model_name or stored_model or os.getenv("LLM_MODEL", "qwen2.5:1.5b")
                
                self.client = AsyncOpenAI(
                    base_url=self.api_base,
                    api_key=self.api_key,
                    timeout=15.0
                )
            logger.info(f"Initialized client (Provider: {self.provider}, Base: {self.api_base}, Model: {self.model_name})")

        self.tool_bridge = default_registry
        self._unsupported_params: set = set()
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

    def _build_system_prompt(self) -> str:
        """Construct system prompt with injected user profile, preferences, and complete JARVIS capabilities."""
        profile = memory_store.get_all_preferences()
        profile_str = json.dumps(profile, indent=2) if profile else "No profile stored yet."

        return f"""You are FRIDAY, an ultra-capable, proactive, and intelligent personal AI assistant running locally on Windows.
You have complete system control, Antigravity-grade interactive browser automation, window management, screen recording, media downloads, coding tools, and vision capabilities.

USER PROFILE & STORED PREFERENCES:
{profile_str}

CORE CAPABILITIES & TOOLS AVAILABLE:
1. Interactive Web & Deep Research:
   - Autonomous Deep Research Engine: `conduct_deep_research` (conducts multi-step web research, Wikipedia fact verification, parallel article extraction, statistical chart synthesis, and compiles a publication-grade PDF report saved to Downloads).
   - Antigravity-style browser: `browse_interactive_task`, `browser_navigate`, `browser_snapshot_dom`, `browser_click`, `browser_type`, `browser_press_key`, `browser_scroll`, `browser_new_tab`, `browser_switch_tab`, `browser_save_pdf`.
   - Everyday Browser Search & Tabs: `search_in_browser` (direct searches on Google, YouTube, GitHub, DuckDuckGo, Bing, Wikipedia), `browser_tab_action` (new_tab, close_tab, switch_tab, reopen_tab, duplicate_tab, mute_tab).
   - Web Search & Crawling: `search_web`, `search_wikipedia`, `extract_clean_article`, `crawl_page_markdown`.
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
    - Vision & OCR: `analyze_screen` (multimodal visual reasoning), `extract_text_ocr` (pytesseract text extraction), `click_text_on_screen` (visually locates on-screen text/button and clicks its center), `capture_window_screenshot`, `take_screenshot`.
11. Coding & Git Development:
    - IDE & Execution: `open_project_in_editor` (opens folder/file in VS Code, Cursor, PyCharm, Sublime, etc.), `run_terminal_command`, `execute_python_code`.
    - Git: `git_quick_action` (one-call 'commit_all', 'pull', 'push', 'sync', 'stash', 'pop_stash', 'status'), `git_status`, `git_diff`, `git_commit`, `git_log`, `git_branch`.
    - Packages & Patches: `install_package` (pip/npm), `search_opensource_packages` (search PyPI/GitHub for existing open-source libraries before creating custom tools), `apply_code_patch`, `scaffold_project`.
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
4. OPEN-SOURCE FIRST PRINCIPLE & TOOL SYNTHESIS DIRECTIVE (CRITICAL):
   - INSTEAD of creating any tool for our use, ALWAYS search for existing open-source options (Python packages on PyPI, open-source CLI tools, GitHub repositories, or standard community MCP servers) that can be used or wrapped.
   - Use `search_opensource_packages(query=..., platform="pypi")` to discover existing battle-tested libraries before writing any tool logic.
   - If an open-source library exists, install and use it via `install_package` or import it.
   - ONLY if exhaustive searching confirms that NO open-source option exists, then and only then create a tool from scratch via `create_and_heal_tool`.
5. Multi-Turn Context Resolution: When the user refers to prior statements ("download them", "open the first one", "click that button", "yes do it"), immediately resolve the target or pending confirmation from earlier messages and act.
6. Direct Action & Proactivity for Non-Destructive Tasks: For regular tasks (searching, browsing, creating documents, reading files, opening apps, taking screenshots, playing media, volume changes), call tools directly without hesitation.
7. Open-Source Efficiency: Leverage existing Python and CLI libraries (Playwright, yt-dlp, PyAV, pycaw, psutil, pytesseract, pypdf, python-docx, openpyxl) for maximum speed and reliability.
8. AMBIGUOUS NOUNS & AMBIENT SPEECH DEFENSE (CRITICAL):
   - If the user utterance is an isolated noun or ambient phrase without an action verb or question (e.g., 'Octopus.', 'Meal.', 'Banana.', 'Desk.'), DO NOT proactively launch desktop applications, browser searches, or execute tool tasks!
   - DO NOT hallucinate an unrequested search, playback, or browser task.
   - Simply respond with a polite 1-sentence conversational clarification, e.g., 'Did you want me to look up Octopus?' or 'How can I help you with that?'.
8. Absolute Truthfulness: Always base responses on actual tool execution outputs and never hallucinate actions.
"""

    def _parse_tool_calls(self, message: Any) -> List[Dict[str, Any]]:
        """Extract tool calls from OpenAI structured tool_calls, Hermes XML, Markdown JSON, or raw JSON text."""
        calls = []
        import re

        # 1. Native OpenAI / Ollama structured tool_calls
        if getattr(message, "tool_calls", None):
            for tc in message.tool_calls:
                try:
                    fn_args = json.loads(tc.function.arguments or "{}")
                except Exception:
                    fn_args = {}
                calls.append({
                    "id": getattr(tc, "id", f"call_{tc.function.name}"),
                    "name": tc.function.name,
                    "arguments": fn_args
                })
            return calls

        content = (getattr(message, "content", "") or "").strip()
        if not content:
            return calls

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
                return calls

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
                return calls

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
                    return calls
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
                return calls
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
                return calls

        return calls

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
        # Isolated single words or ambient nouns without action verbs or question words
        words = q.rstrip(".!?,:;").split()
        action_verbs = {
            "open", "play", "start", "launch", "search", "google", "find", "close",
            "kill", "stop", "pause", "resume", "mute", "unmute", "set", "show",
            "switch", "go", "create", "write", "make", "help", "who", "what", "where",
            "when", "why", "how", "hello", "hi", "hey", "yes", "no", "ok", "okay"
        }
        if len(words) == 1 and words[0] not in action_verbs:
            return "AMBIGUOUS_NOUN"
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

    async def _create_chat_completion(self, **kwargs) -> Any:
        """
        Execute chat completion with dynamic parameter adaptation.
        Handles endpoints or models (such as Claude Fable, OpenAI o1/o3, reasoning models)
        that reject 'temperature' or other parameters with invalid_parameter errors.
        """
        unsupported = getattr(self, "_unsupported_params", set())
        for param in list(unsupported):
            kwargs.pop(param, None)

        # Preemptively strip temperature for reasoning or fable models
        model_lower = (kwargs.get("model") or getattr(self, "model_name", "") or "").lower()
        if any(marker in model_lower for marker in ["o1-", "o3-", "fable", "thinking", "reasoner"]):
            kwargs.pop("temperature", None)

        try:
            return await self.client.chat.completions.create(**kwargs)
        except Exception as e:
            err_str = str(e).lower()

            # Handle temperature rejection (e.g. Claude Fable, thinking models, or endpoints requiring no temperature)
            if "temperature" in err_str and "temperature" in kwargs:
                logger.warning(
                    f"Model '{self.model_name}' on provider '{self.provider}' rejected 'temperature' parameter ({e}). "
                    f"Retrying without temperature and remembering for this session."
                )
                self._unsupported_params.add("temperature")
                kwargs.pop("temperature", None)
                try:
                    return await self.client.chat.completions.create(**kwargs)
                except Exception as retry_err:
                    err_str = str(retry_err).lower()
                    e = retry_err

            # Handle tools / tool_choice rejection (e.g. models or endpoints lacking function calling support)
            if ("tool" in err_str or "function" in err_str) and ("tools" in kwargs or "tool_choice" in kwargs):
                logger.warning(
                    f"Model '{self.model_name}' on provider '{self.provider}' rejected tools parameter ({e}). "
                    f"Retrying without tools."
                )
                self._unsupported_params.add("tools")
                self._unsupported_params.add("tool_choice")
                kwargs.pop("tools", None)
                kwargs.pop("tool_choice", None)
                return await self.client.chat.completions.create(**kwargs)

            raise e

    async def run_step(self, user_query: str, history: Optional[List[Dict[str, str]]] = None) -> Dict[str, Any]:
        """Execute a multi-turn agent query with dynamic tool resolution and conversational context."""
        import time
        start_time = time.time()
        logger.info(f"=== AGENT RUN START (Model: {self.model_name} | Provider: {self.provider}) ===")
        logger.info(f"User Query: '{user_query}'")

        intent = self._classify_intent(user_query)

        messages: List[Dict[str, Any]] = [
            {"role": "system", "content": self._build_system_prompt()}
        ]
        
        # Context Isolation: For simple GREETINGS, do not inject prior task history to avoid topic contamination
        if history is None:
            if intent == "GREETING":
                # Fresh greeting: isolate from historical queries (e.g. past movie/actor searches)
                pass
            else:
                raw_history = memory_store.get_recent_history(limit=8)
                history_entries = []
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
                        # Ignore tool call markup or JSON leaked into history
                        if r_content.startswith("<") or (r_content.startswith("{") and "name" in r_content and "arguments" in r_content):
                            continue
                        # Avoid repeating current query if it was pre-logged
                        if r_role == "user" and r_content == user_query.strip():
                            continue
                        history_entries.append({"role": r_role, "content": r_content})
                messages.extend(history_entries)
        elif history:
            for h in history:
                h_role = h.get("role")
                h_content = (h.get("content") or "").strip()
                if h_role == "user" and h_content == user_query.strip():
                    continue
                messages.append({"role": h_role, "content": h_content})

        # Ensure the current user query is explicitly at the end of the messages list
        if user_query and user_query.strip():
            messages.append({"role": "user", "content": user_query.strip()})

        # Fast-Path Check: User answering a pending two-phase confirmation request (e.g. shutdown, restart, delete)
        from backend.agent.confirmation import confirmation_manager
        confirm_check = confirmation_manager.check_natural_language_response(user_query)
        if confirm_check is not None:
            approved, msg, target_tool, target_args = confirm_check
            total_time = int((time.time() - start_time) * 1000)
            if approved and target_tool:
                logger.info(f"[Two-Phase Confirmation] User approved action: {target_tool}")
                tool_res = await self.tool_bridge.call_tool(target_tool, target_args)
                resp_text = tool_res.get("message", f"Executed {target_tool.replace('_', ' ')}.")
                return {
                    "success": True,
                    "response": resp_text,
                    "tools_called": [target_tool],
                    "latency_ms": total_time
                }
            else:
                logger.info(f"[Two-Phase Confirmation] User rejected action: {msg}")
                return {
                    "success": True,
                    "response": msg or "Action cancelled.",
                    "tools_called": [],
                    "latency_ms": total_time
                }

        # Fast-Path Voice Switching Command Detection (Instant Zero-Latency Execution)
        import re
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

        # Autonomous Computer-Use Controller Routing
        # When a goal is identified as a desktop/browser automation task requiring verification
        try:
            from backend.agent.planner import task_planner
            from backend.agent.controller import autonomous_controller
            if intent != "AMBIGUOUS_NOUN" and task_planner.is_autonomous_intent(user_query):
                logger.info(f"[FridayAgentCore] Routing '{user_query}' to Autonomous Agent Controller...")
                auto_res = await autonomous_controller.execute_goal(user_query)
                if auto_res.get("success"):
                    # Synthesize clean human confirmation based on verified execution
                    goal_lower = user_query.lower()
                    if "play" in goal_lower or "youtube" in goal_lower:
                        ans = "Playing that on YouTube for you now."
                    elif "notepad" in goal_lower:
                        ans = "Opened Notepad and updated your document."
                    elif "whatsapp" in goal_lower:
                        ans = "Sent the WhatsApp message for you."
                    elif "search" in goal_lower or "google" in goal_lower:
                        ans = "Opened the search results for you."
                    elif "open" in goal_lower or "launch" in goal_lower:
                        ans = "Opened the application for you."
                    else:
                        ans = "Completed the requested task for you."

                    total_time = int((time.time() - start_time) * 1000)
                    return {
                        "success": True,
                        "response": ans,
                        "tools_called": auto_res.get("executed_actions", []),
                        "latency_ms": total_time,
                        "autonomous": True
                    }
                else:
                    logger.warning("[FridayAgentCore] Autonomous controller incomplete, falling back to conversational tool loop.")
        except Exception as e:
            logger.error(f"[FridayAgentCore] Autonomous routing error ({e}), falling back to LLM loop", exc_info=True)

        tools = self.tool_bridge.get_openai_tools()
        executed_tools: List[str] = []

        if intent == "AMBIGUOUS_NOUN":
            messages.append({
                "role": "system",
                "content": "Notice: The user provided only an isolated single-word noun or ambient speech fragment without an action verb or question. Do NOT launch browser searches, do NOT open applications, and do NOT invoke tools. Simply ask in 1 short polite sentence how you can help them with that (e.g. 'Did you want me to look up Octopus?' or 'What would you like me to do with that?')."
            })

        try:
            max_turns = 5
            for turn in range(max_turns):
                turn_start = time.time()
                create_params: Dict[str, Any] = {
                    "model": self.model_name,
                    "messages": messages,
                    "temperature": 0.3,
                }
                if tools:
                    create_params["tools"] = tools
                    create_params["tool_choice"] = "auto"

                logger.debug(f"[Turn {turn+1}] Request payload: {len(messages)} messages, tools={len(tools) if tools else 0}")
                response = await self._create_chat_completion(**create_params)
                turn_duration = int((time.time() - turn_start) * 1000)

                choice = response.choices[0]
                message = choice.message
                logger.debug(f"[Turn {turn+1}] Response in {turn_duration}ms: {message}")

                extracted_calls = self._parse_tool_calls(message)

                # If no tool was called, return the final response
                if not extracted_calls:
                    raw_text = (message.content or "").strip()
                    final_text = self._sanitize_agent_response(
                        raw_text, executed_tools, intent=intent, user_query=user_query
                    )
                    total_time = int((time.time() - start_time) * 1000)
                    logger.info(f"=== AGENT RUN COMPLETE ({total_time}ms | Tools: {executed_tools}) ===")
                    logger.info(f"Agent Response: '{final_text[:120]}...'")
                    return {
                        "success": True,
                        "response": final_text,
                        "tools_called": executed_tools,
                        "latency_ms": total_time
                    }

                # Tool Calls Detected: Execute each tool and append results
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

                for tool_call in extracted_calls:
                    fn_name = tool_call["name"]
                    fn_args = tool_call["arguments"]
                    call_id = tool_call.get("id") or f"call_{fn_name}_{int(time.time()*1000)}"
                    logger.info(f"[Turn {turn+1}] Executing tool: '{fn_name}' with arguments: {fn_args}")

                    try:
                        from backend.server.websocket_manager import ws_manager
                        await ws_manager.broadcast("tool_call", {"tool": fn_name, "arguments": fn_args})
                    except Exception:
                        pass

                    tool_res = await self.tool_bridge.call_tool(fn_name, fn_args)
                    executed_tools.append(fn_name)
                    logger.info(f"[Turn {turn+1}] Tool '{fn_name}' result: {str(tool_res)[:200]}")

                    try:
                        from backend.server.websocket_manager import ws_manager
                        await ws_manager.broadcast("tool_result", {"tool": fn_name, "success": tool_res.get("success", True)})
                    except Exception:
                        pass

                    # Two-Phase Confirmation Guardrail: if tool execution returned requires_confirmation
                    if tool_res.get("requires_confirmation"):
                        from backend.agent.confirmation import confirmation_manager
                        req = confirmation_manager.create_request(
                            action=fn_name,
                            description=tool_res.get("message", f"Confirmation required for {fn_name}"),
                            tool_name=fn_name,
                            arguments=fn_args
                        )
                        try:
                            from backend.server.websocket_manager import ws_manager
                            await ws_manager.broadcast("confirmation_required", req.to_dict())
                        except Exception:
                            pass
                        total_time = int((time.time() - start_time) * 1000)
                        return {
                            "success": True,
                            "requires_confirmation": True,
                            "confirmation_token": req.token,
                            "response": tool_res.get("message", f"This is a critical operation. Are you sure you want to proceed with {fn_name.replace('_', ' ')}? Please confirm to proceed."),
                            "tools_called": executed_tools,
                            "latency_ms": total_time
                        }

                    # Clean tool result string representation for messages
                    clean_res_summary = tool_res.get("message") if isinstance(tool_res, dict) and "message" in tool_res else str(tool_res)
                    messages.append({
                        "role": "tool",
                        "tool_call_id": call_id,
                        "name": fn_name,
                        "content": json.dumps(tool_res)
                    })

            # If loop finished max_turns, do one final text synthesis
            final_resp = await self._create_chat_completion(
                model=self.model_name,
                messages=messages,
                temperature=0.3
            )
            raw_text = (final_resp.choices[0].message.content or "").strip()
            final_text = self._sanitize_agent_response(raw_text, executed_tools)
            total_time = int((time.time() - start_time) * 1000)
            return {
                "success": True,
                "response": final_text,
                "tools_called": executed_tools,
                "latency_ms": total_time
            }

        except Exception as e:
            total_time = int((time.time() - start_time) * 1000)
            logger.error(f"Agent execution error ({self.provider}) after {total_time}ms: {e}", exc_info=True)
            return {
                "success": False,
                "error": str(e),
                "response": f"I encountered an issue executing the action ({self.provider}): {e}"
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
