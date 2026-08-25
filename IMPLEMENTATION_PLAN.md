# Open-Source Renewal & Modernization Master Implementation Plan

This document outlines the complete architectural renewal roadmap for **FRIDAY AI**, replacing legacy synchronous and fragmented dependencies with a unified, high-performance, open-source stack.

---

## 🏗️ Renewed Architectural Stack Summary

| Component | Legacy Implementation | Renewed Open-Source Stack | Status |
|---|---|---|---|
| **Web & API Framework** | Flask + Flask-SocketIO | **FastAPI + Uvicorn + Native WebSockets** | ✅ Completed |
| **Voice Activity Detection** | Webrtcvad / PyAudio energy | **Silero VAD v5 (32ms streaming chunks, barge-in)** | ✅ Completed |
| **Speech-to-Text (STT)** | SpeechRecognition / PyAudio | **faster-whisper (CTranslate2 INT8 quantized)** | ✅ Completed |
| **Text-to-Speech (TTS)** | Pyttsx3 / Edge-TTS | **edge-tts (Neural async) + Barge-In interruption** | ✅ Completed |
| **Agent Reasoning Core** | Regex router (120KB) + Custom planner | **Async Agent Core (Ollama Qwen 2.5 / Hermes 3 + Groq Cloud)** | ✅ Completed |
| **Memory & Facts Store** | JSON files / ChromaDB | **SQLite + FTS5 Full-Text Semantic Search** | ✅ Completed |
| **Tool Protocol** | Custom dictionary dispatchers | **Model Context Protocol (MCP Bridge & OpenAI Schemas)** | ✅ Completed |
| **Scheduling & Alarms** | Thread sleep / Custom loops | **APScheduler (MemoryJobStore + SQLite)** | ✅ Completed |
| **Information & Search** | Google Scrapers / SerpAPI | **DuckDuckGo (`ddgs`) + Open-Meteo Weather (0 API key)** | ✅ Completed |
| **Browser Automation** | Selenium / Direct Chrome launch | **Playwright CDP Web Agent (`browse_and_summarize`)** | ✅ Completed |
| **Coding & Terminal Tools**| Ad-hoc sub-processes | **Sandboxed Terminal Execution & Safe File MCP Tools** | ✅ Completed |
| **Autonomous Coding Agent**| Monolithic single script | **Aider-Style Refactor Engine & Test Self-Debugging Loop** | ✅ Completed |
| **Multimodal Screen Vision**| None | **Pillow Screen Grab + Groq Vision (`llama-3.2-11b-vision`)** | ✅ Completed |
| **App & Window Control** | Legacy ctypes / Win32 | **Modern pygetwindow & Windows Shell API MCP Tools** | ✅ Completed |
| **Legacy Code Removal** | 100KB+ duplicate legacy files | **20,900+ lines removed; clean modular architecture** | ✅ Completed |

---

## 📋 Phase-by-Phase Roadmap

### Phase 1: Core Foundation & Communication (Completed)
- [x] Create dedicated Git branch: `architecture-renewal-open-stack`.
- [x] Configure Python dependencies (`fastapi`, `uvicorn`, `silero-vad`, `mcp`, `groq`, `apscheduler`, `faster-whisper`, `ddgs`).
- [x] Build `backend/voice/vad.py` with Silero VAD v5 32ms audio buffer processor.
- [x] Build `backend/memory/store.py` with SQLite FTS5 semantic fact search and user profiles.
- [x] Build `backend/tools/mcp_bridge.py` and `backend/tools/registry.py`.
- [x] Build `backend/server/app.py` and `backend/server/websocket_manager.py`.
- [x] Implement dual LLM support in `backend/agent/core.py` (Local Ollama default + Groq Cloud `openai/gpt-oss-120b`).
- [x] Create comprehensive test suite `tests/test_renewed_stack.py`.

### Phase 2: Dashboard UI & Provider Controls (Completed)
- [x] Fix Jinja2 `url_for` template asset resolution in FastAPI.
- [x] Implement `/api/history`, `/api/artifacts`, `/api/models`, `/api/briefing`, `/api/session/state`.
- [x] Add real-time Provider Status Pill in header (`🦙 Ollama` / `⚡ Groq`).
- [x] Add dynamic settings modal with Groq API key input, model selectors, and instant `⚡ Test Model Connection` tool.
- [x] Add Quick Action test toolbar (Weather, Timer, Search, Screenshot, Clipboard, Volume).

### Phase 3: Modern File, Code & System Automation Tools (Completed)
- [x] **File Management Tool Module** (`backend/tools/files.py`):
  - `read_file`, `write_file`, `list_directory`, `search_files`, `delete_file`.
- [x] **Developer & Terminal Execution Module** (`backend/tools/coding.py`):
  - `run_terminal_command`, `execute_python_code`.
- [x] **Application & Window Manager** (`backend/tools/apps.py`):
  - `launch_app`, `list_windows`, `focus_window`, `close_window`.
- [x] **System Diagnostics & Health Check** (`backend/tools/health.py`):
  - `get_system_health`.
- [x] Register all modules in `backend/tools/registry.py`.

### Phase 4: Autonomous Workflows & Screen Vision (Completed)
- [x] **Multimodal Screen Vision** (`backend/tools/vision.py`):
  - `analyze_screen` with Groq Vision (`llama-3.2-11b-vision-preview`) & local fallback.
- [x] **Autonomous Coding Engine** (`backend/agent/coder.py`):
  - `refactor_code_file` (structured file modifications).
  - `auto_debug_tests` (iterative test-driven self-debugging loop).
- [x] **Autonomous Web Research** (`backend/tools/browser_agent.py`):
  - `browse_and_summarize` (autonomous web search, navigation & content extraction).
- [x] **Dashboard Workbench Integration** (`frontend/templates/index.html`, `frontend/static/js/coding-workbench.js`):
  - Interactive Coding and Screen Vision UI tabs.
  - Real-time WebSocket event client (`frontend/static/js/websocket-client.js`).

### Phase 5: Systematic Legacy Code Deletion & Cleanup (Completed)
- [x] Removed **20,947 lines** of obsolete monolithic code across:
  - `backend/core/` (all 14 legacy files removed).
  - `backend/agent/friday_agent.py`, `tool_dispatcher.py`, `backend/agent/workflows/`.
  - `backend/utils/intent_router.py`, `prompts.py`, `voice_trigger/`.
  - `frontend/routes/` (Flask blueprints removed).
  - Duplicate tool files in `backend/tools/`.

### Phase 6: Verification, Launcher & Documentation (Completed)
- [x] Extend test suite in `tests/test_renewed_stack.py` (13/13 passing tests).
- [x] Add one-click launcher scripts: `start.ps1` and `start.bat`.
- [x] Update `README.md` and `IMPLEMENTATION_PLAN.md` with complete documentation.
