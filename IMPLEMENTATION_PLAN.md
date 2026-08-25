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
| **Browser Automation** | Selenium / Direct Chrome launch | **Playwright CDP Web Agent** | ✅ Completed |
| **Coding & Terminal Tools**| Ad-hoc sub-processes | **Sandboxed Terminal Execution & Safe File MCP Tools** | 🟡 In Progress |
| **App & Window Control** | Legacy ctypes / Win32 | **Modern pygetwindow & Windows Shell API MCP Tools** | 🟡 In Progress |
| **Legacy Code Removal** | 100KB+ duplicate legacy files | **Systematic archival and clean directory pruning** | 🟡 In Progress |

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
- [x] Create comprehensive test suite `tests/test_renewed_stack.py` (7/7 tests passing).

### Phase 2: Dashboard UI & Provider Controls (Completed)
- [x] Fix Jinja2 `url_for` template asset resolution in FastAPI.
- [x] Implement `/api/history`, `/api/artifacts`, `/api/models`, `/api/briefing`, `/api/session/state`.
- [x] Add real-time Provider Status Pill in header (`🦙 Ollama` / `⚡ Groq`).
- [x] Add dynamic settings modal with Groq API key input, model selectors, and instant `⚡ Test Model Connection` tool.
- [x] Add Quick Action test toolbar (Weather, Timer, Search, Screenshot, Clipboard, Volume).

### Phase 3: Modern File, Code & System Automation Tools (Current Phase)
- [ ] **File Management Tool Module** (`backend/tools/files.py`):
  - `read_file(path, start_line, end_line)`
  - `write_file(path, content, overwrite)`
  - `list_directory(path, recursive)`
  - `search_files(path, pattern)`
- [ ] **Developer & Terminal Execution Module** (`backend/tools/coding.py`):
  - `run_terminal_command(command, timeout)` with output capture and error handling.
  - `execute_python_code(code)` safe in-process sandbox.
- [ ] **Application & Window Manager** (`backend/tools/apps.py`):
  - `launch_app(app_name_or_path)`
  - `list_windows()`
  - `focus_window(title)`
  - `close_window(title)`
- [ ] Register all new modules in `backend/tools/registry.py`.

### Phase 4: Systematic Legacy Code Deletion & Cleanup
- [ ] Safely remove legacy monolithic files:
  - `backend/core/` (legacy `model.py`, `tts.py`, `stt.py`, `chatbot.py`, `coding_agent.py`, `session_memory.py`, `user_profile.py`, `intent_cache.py`, `voice_runtime.py`, `action_plan.py`, `llm.py`).
  - `backend/agent/friday_agent.py` (101KB legacy planner), `tool_dispatcher.py`.
  - `backend/utils/intent_router.py` (120KB regex engine), `prompts.py`.
  - `frontend/routes/` (legacy Flask blueprints superseded by FastAPI).
  - Outdated duplicate files in `backend/tools/` (`downloader.py`, `files.py`, `screenshot.py`, `system.py`, `window.py`, `reminders.py`).

### Phase 5: Verification, Benchmarking & Documentation
- [ ] Extend test suite in `tests/test_renewed_stack.py` to cover all new file, terminal, and window tools.
- [ ] Run full test suite and verify 100% pass rate.
- [ ] Verify live dashboard functionality with zero 404s or console warnings.
- [ ] Update `README.md` with renewed setup instructions, environment configurations, and command-line usage.
