# FRIDAY AI — Master Implementation & Open-Source Modernization Plan

This document outlines the complete architectural renewal roadmap, open-source library replacement audit, and systematic cleanup plan for **FRIDAY AI**.

---

## 🏛️ Comprehensive Architectural Stack & Open-Source Library Mapping

| Subsystem | Legacy / Manual Approach | Replaced With Open-Source Library | Benefits & Capabilities | Status |
|---|---|---|---|---|
| **Web & API Framework** | Flask (509 lines) + Flask-SocketIO | **FastAPI + Uvicorn + WebSockets** | Async non-blocking endpoints, OpenAPI docs, low-latency WebSocket streaming | ✅ Completed |
| **Autonomous Agent Engine** | Monolithic custom planner (`friday_agent.py`) | **NousResearch Hermes Autonomous Agent** | Self-improving skill creation (`data/skills/`), AST validation, multi-step goal planning | ✅ Completed |
| **LLM Inference & Providers** | Hardcoded single provider | **Ollama (`http://localhost:11434/v1`) + Groq Cloud (`AsyncGroq`)** | Zero-cost local inference (Hermes 3, Qwen 2.5) + ultra-fast cloud speed (`gpt-oss-120b`, `llama-3.3-70b`) | ✅ Completed |
| **Tool Protocol** | Custom regex router (120KB) & dict dispatchers | **Model Context Protocol (`mcp` SDK)** | Standardized OpenAI JSON schemas, dynamic tool registry, hot-loadable skills | ✅ Completed |
| **Web Scraping & Crawling** | Ad-hoc Playwright inner_text extraction | **Crawl4AI (`crawl4ai`)** | 25k★ LLM-ready clean Markdown, BM25 content filtering, media extraction, anti-bot evasion | ✅ Completed |
| **Voice Activity Detection** | `webrtcvad` / PyAudio RMS threshold | **Silero VAD v5 (`silero-vad`)** | 32ms low-latency streaming chunks, neural voice detection, Barge-In cancellation | ✅ Completed |
| **Speech-to-Text (STT)** | `SpeechRecognition` / Google STT | **faster-whisper (`faster-whisper`)** | CTranslate2 INT8 quantized Whisper model running locally with GPU/CPU acceleration | ✅ Completed |
| **Text-to-Speech (TTS)** | `pyttsx3` (robotic) | **Edge-TTS (`edge-tts`)** | High-quality Microsoft Neural speech with instant Barge-In interruption | ✅ Completed |
| **Memory & Facts Engine** | Raw JSON files / Heavy ChromaDB | **SQLite + FTS5 (`sqlite3`)** | Zero-dependency embedded storage, sub-millisecond full-text search, user preferences store | ✅ Completed |
| **Job Scheduling** | Manual `time.sleep` background threads | **APScheduler (`apscheduler`)** | Persistent cron jobs, countdown timers, memory job stores, Windows desktop notifications | ✅ Completed |
| **Computer & Audio Automation** | Ad-hoc win32 ctypes | **`pycaw` + `pyautogui` + `screen-brightness-control`** | Windows Core Audio COM endpoints, display backlight, clipboard, synthetic input | ✅ Completed |
| **Multimodal Screen Vision** | Manual Tesseract OCR | **Pillow + Groq Vision (`llama-3.2-11b-vision`)** | Full screen diagnostics, visual window understanding, terminal error inspection | ✅ Completed |
| **Autonomous Coding & Debugging** | Single monolithic script | **Aider-Style Autonomous Coding Loop** | Multi-file refactoring, automated `pytest` execution, traceback diagnosis & iterative auto-fix | ✅ Completed |

---

## 🧹 Project Cleanup Plan & Execution

### 1. Legacy Monolithic Files Removed (23,400+ lines pruned)
- **`backend/core/`**: Deleted 14 obsolete monolithic files (`model.py`, `tts.py`, `stt.py`, `chatbot.py`, `coding_agent.py`, `session_memory.py`, `user_profile.py`, `intent_cache.py`, `voice_runtime.py`, `action_plan.py`, `llm.py`).
- **`backend/agent/`**: Deleted legacy 101KB planner `friday_agent.py`, `tool_dispatcher.py`, and `workflows/`.
- **`backend/utils/`**: Deleted 120KB regex engine `intent_router.py`, `prompts.py`, and `voice_trigger/`.
- **`frontend/routes/`**: Deleted 16 legacy Flask blueprint files.
- **`frontend/__init__.py`**: Replaced 509-line legacy Flask server with clean FastAPI export.
- **`tests/`**: Deleted 21 obsolete test files referencing deleted legacy code.
- **`tmp/`**: Cleaned legacy scratch benchmark files and test images.

### 2. Standardized Directory Structure
```
All-Rounder-Ai-Agent/
├── backend/
│   ├── agent/
│   │   ├── core.py             # Dual Ollama + Groq multi-turn agent core
│   │   ├── coder.py            # Autonomous coding & test self-debugging engine
│   │   └── hermes_agent.py     # NousResearch Hermes autonomous skill creation & goal engine
│   ├── memory/
│   │   └── store.py            # SQLite + FTS5 full-text semantic memory & user profile
│   ├── server/
│   │   ├── app.py              # FastAPI REST server & provider reconfiguration
│   │   └── websocket_manager.py # Live bi-directional WebSocket telemetry manager
│   ├── tools/
│   │   ├── apps.py             # App launcher & Windows manager
│   │   ├── browser_agent.py    # Playwright CDP web agent
│   │   ├── coding.py           # Sandboxed terminal & Python code execution
│   │   ├── crawler.py          # Crawl4AI LLM-optimized web scraper
│   │   ├── desktop.py          # Windows audio (pycaw), brightness, screenshots
│   │   ├── files.py            # Safe filesystem operations
│   │   ├── gui.py              # Mouse, keyboard, clipboard automation
│   │   ├── health.py           # Pre-flight system diagnostics & hardware check
│   │   ├── mcp_bridge.py       # Model Context Protocol bridge & OpenAI schemas
│   │   ├── registry.py         # Central registry aggregating all tool modules
│   │   ├── scheduler.py        # APScheduler background timers & toast notifications
│   │   ├── search.py           # DuckDuckGo search & Open-Meteo live weather
│   │   └── vision.py           # Screen capture & multimodal vision diagnostics
│   └── voice/
│       ├── vad.py              # Silero VAD v5 32ms streaming chunk processor
│       └── engine.py           # faster-whisper STT + edge-tts neural audio + Barge-In
├── data/
│   ├── memory.db               # Embedded SQLite database
│   └── skills/                 # Dynamically generated Hermes Python skills
├── frontend/
│   ├── static/
│   │   ├── css/                # Glassmorphism dark mode stylesheet
│   │   └── js/                 # Modular controllers (WebSocket, Coding, Vision, Settings)
│   └── templates/
│       └── index.html          # Interactive Web Dashboard
├── tests/
│   ├── conftest.py             # Pytest safety fixtures & mock stubs
│   └── test_renewed_stack.py   # 16 comprehensive integration test suites
├── start.ps1                   # One-click PowerShell launcher
├── start.bat                   # One-click Windows Batch launcher
├── main.py                     # Main CLI, Voice, and Web Dashboard entrypoint
└── requirements.txt            # Modern minimal open-source dependencies
```

---

## 🔮 Future Open-Source Enhancements & Suggestions

| Capability | Proposed Open-Source Library | Purpose |
|---|---|---|
| **Local Vector Embeddings** | **`fastembed` / `sqlite-vec`** | Fast CPU/GPU vector embeddings directly inside SQLite without heavy vector database daemons. |
| **Isolated Execution Sandbox** | **`e2b` / Local Docker Engine** | Secure, isolated sandbox environments for running untrusted LLM-generated code. |
| **Low-Latency Voice Streaming** | **`livekit` / WebRTC** | Full-duplex voice streaming between frontend and Python backend with sub-300ms round-trip latency. |
| **Local Vision Fallback** | **`vllm` / `llama.cpp` (`Qwen2-VL`)** | High-speed local multimodal vision inference without cloud dependencies. |

---

## 🧪 Verification Checklist

- [x] All 16 unit and integration test suites pass (`pytest tests/ -v`).
- [x] FastAPI web server loads on `http://127.0.0.1:9999` with zero 404 errors.
- [x] Bi-directional WebSocket stream connects to `ws://127.0.0.1:9999/ws`.
- [x] Ollama and Groq dual-provider dynamic switching verified.
- [x] Dynamic Hermes skill creation (`data/skills/`) and hot-loading verified.
- [x] Crawl4AI web extraction verified with fallback safety.
- [x] One-click Windows bootstrap launchers (`start.ps1`, `start.bat`) verified.
