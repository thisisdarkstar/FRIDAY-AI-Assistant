<div align="center">

# 🌌 F.R.I.D.A.Y. AI 2.0
### *Next-Generation Autonomous Multi-Agent Desktop & Voice Assistant*

<br/>

[![Platform](https://img.shields.io/badge/Platform-Windows_10_%2F_11-0078D6?style=for-the-badge&logo=windows&logoColor=white)]()
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)]()
[![FastAPI](https://img.shields.io/badge/FastAPI-2.0_Async_Core-009688?style=for-the-badge&logo=fastapi&logoColor=white)]()
[![React](https://img.shields.io/badge/Frontend-React_18_%2B_Vite-61DAFB?style=for-the-badge&logo=react&logoColor=black)]()
[![Three.js](https://img.shields.io/badge/Visualizer-Three.js_3D_Globe-000000?style=for-the-badge&logo=threedotjs&logoColor=white)]()
[![MCP](https://img.shields.io/badge/Protocol-MCP_Tools-8A2BE2?style=for-the-badge)]()
[![LLM](https://img.shields.io/badge/LLM-Groq_%2B_Ollama-FF6B6B?style=for-the-badge&logo=openai&logoColor=white)]()

<br/>

[![VAD](https://img.shields.io/badge/VAD-Silero_v5_32ms-4ECDC4?style=flat-square)]()
[![Voice Pipeline](https://img.shields.io/badge/Voice-Pipecat_Streaming-FF9F43?style=flat-square)]()
[![TTS](https://img.shields.io/badge/TTS-Edge--TTS_%2B_Kokoro-5f27cd?style=flat-square)]()
[![STT](https://img.shields.io/badge/STT-faster--whisper-ee5253?style=flat-square)]()
[![Memory](https://img.shields.io/badge/Memory-SQLite_FTS5-10ac84?style=flat-square&logo=sqlite&logoColor=white)]()
[![Scheduler](https://img.shields.io/badge/Scheduler-APScheduler_v3-ff6b6b?style=flat-square)]()
[![Browser](https://img.shields.io/badge/Browser-Playwright_CDP-2EAD33?style=flat-square&logo=playwright&logoColor=white)]()
[![Display](https://img.shields.io/badge/Display-Multi--Monitor_DPI_V2-00b894?style=flat-square)]()
[![Research](https://img.shields.io/badge/Research-Deep_Engine_%2B_PDF-0984e3?style=flat-square)]()
[![Sandbox](https://img.shields.io/badge/Sandbox-Self--Healing_Tools-e17055?style=flat-square)]()

</div>

---

## ⚡ Overview

**FRIDAY AI 2.0** is an open-source, production-grade autonomous personal AI assistant built on an async-first architecture. It features a full-screen **3D Holographic Cyber Globe Visualizer (Three.js)**, **Full-Duplex Streaming Voice with Acoustic Echo Gating & Barge-In**, **Model Context Protocol (MCP)** tool execution, and **Dual Local (Ollama) / Cloud (Groq)** multi-turn reasoning.

---

## 🌟 Core Capabilities

### 🎙️ 1. Real-Time Streaming Voice Engine & Barge-In
- **Silero VAD v5**: Ultra-low latency voice activity detection processing 32ms audio chunks.
- **Acoustic Echo Gating**: Automatically mutes speech-to-text during text-to-speech playback with trailing reverb suppression, completely eliminating audio feedback loops.
- **Full-Duplex Barge-In**: User speech onset immediately interrupts TTS synthesis and halts running audio playback queues.
- **Dual TTS Backends**: High-fidelity neural voice synthesis with `edge-tts` and local offline `Kokoro TTS`.
- **Pipecat Streaming Architecture**: Token-by-token sentence boundary aggregation (`.`, `!`, `?`) for sub-300ms time-to-first-audio.

### 🧠 2. Dual LLM Reasoning & Dynamic Model Switcher
- **Groq Cloud Ultra-Low Latency**:
  - `openai/gpt-oss-120b` — 120B flagship reasoning & multi-turn tool calling (~300ms).
  - `openai/gpt-oss-safeguard-20b` — Ultra-fast 20B tool execution (~140ms).
  - `groq/compound` & `groq/compound-mini` — High-speed multi-agent synthesis & Q&A.
  - `qwen/qwen3.6-27b` — Alibaba 27B deep reasoning with `<think>` tags.
- **Local Ollama Auto-Discovery**:
  - Automatically queries and populates all locally installed models (`qwen2.5-coder:7b`, `deepseek-r1:8b`, `hermes3`, `llama3.2`, `codellama`, etc.).
- **Zero-Token Dynamic Switcher**:
  - Switch between cloud and local models on the fly directly from the Cyberpunk HUD popover without incurring background API overhead.

### 🛠️ 3. Full Computer & OS Automation Suite
- **System Control**: Native volume adjustment, screen brightness, battery/power stats, and real-time screen capture.
- **GUI & Desktop Automation**: PyAutoGUI precision cursor positioning, multi-screen clicking, keyboard typing, and clipboard management.
- **Terminal & Sandboxed Execution**: Secure execution of PowerShell, Bash, and Python commands with timeout monitoring.
- **Filesystem Operations**: Recursive search, reading, writing, and file organization across your drives.
- **Autonomous Browser Agent**: Playwright CDP web automation to browse websites, inspect elements, fill forms, and take web screenshots.
- **Multi-Engine Search**: Parallel privacy-focused search via DuckDuckGo, Yahoo, Wikipedia, and Brave.
- **Background Scheduler**: APScheduler timer and reminder daemon with native Windows toast alerts.

### 💼 4. Everyday Desktop Workflow & Daily Driver Navigation
- **Direct Browser Search**: `search_in_browser(query, engine)` opens the user's default web browser directly searching on Google, YouTube, GitHub, DuckDuckGo, Bing, Wikipedia, Reddit, or X/Twitter.
- **Active Browser Tab Navigation**: `browser_tab_action(action, url)` executes daily browser hotkey operations (`new` with optional URL, `close`, `next`, `prev`, `refresh`, `reopen`, `address_bar`).
- **Named Keyboard Shortcuts**: `press_shortcut(action)` executes everyday shortcuts (`copy`, `paste`, `select_all`, `save`, `undo`, `redo`, `find`, `show_desktop`, `file_explorer`, `task_manager`, `lock_screen`).
- **Visual OCR Screen Clicking**: `click_text_on_screen(text_query)` leverages local PyTesseract OCR to visually detect buttons, labels, and text on screen and clicks or double-clicks their center coordinates.
- **Microsoft Word (.docx) Authoring**: `create_word_document(title, content_markdown)` converts structured Markdown (headings, lists, bold/italic, tables) into clean Microsoft Word documents and opens them on desktop.
- **Quick Drafting & In-Place Pasting**: `draft_and_paste_document(content)` prepares content and immediately pastes via clipboard (`Ctrl+V`) into the foreground app (Slack, Discord, Google Docs, Word, IDE).
- **Messaging & Email**: `send_whatsapp_message` (WhatsApp desktop & web), `send_telegram_message` (Telegram URI & desktop), and `compose_email` (drafts via system mailto: or Web Gmail).
- **Daily Developer Ergonomics**: `open_project_in_editor(directory_path, editor)` launches projects in VS Code, Cursor, PyCharm, Sublime, etc., and `git_quick_action(action)` handles one-click commits, pull, push, sync, stash, and status.

### 🖥️ 5. Multi-Monitor High-DPI Calibration & Workspace Grid Profiles
- **Per-Monitor DPI Awareness V2**: Auto-initializes Windows `SetProcessDpiAwarenessContext(-4)` with `shcore.dll` fallbacks to eliminate coordinate drift and blurring across high-DPI scaling (100%, 125%, 150%, 200%).
- **Multi-Monitor Window Snapping**: Target specific displays (`monitor_index=0, 1...`) or auto-detect current monitor to snap windows (`left`, `right`, `top`, `bottom`, 4-corner quadrants, `center`, `fullscreen`).
- **One-Click Workspace Presets**:
  - `coding`: IDE on Left Half, Terminal on Bottom-Right, Browser on Top-Right.
  - `research`: Web Browser on Left 60%, Notes / Text Editor on Right 40%.
  - `dual_screen_coding`: Fullscreen IDE on Primary Monitor, Browser + Terminal split on Secondary Monitor.
  - `focus`: Centered active application window with minimized background distractions.
- **Persistent Custom Layouts**: Save and restore complete multi-window workspaces (`save_workspace_profile`, `load_workspace_profile`) backed by SQLite.

### 🔬 5. Autonomous Deep Research Engine & Statistical Chart Synthesis
- **Multi-Step Recursive Web Intelligence**: Deconstructs complex queries, searches across multiple search engines, verifies facts against Wikipedia, and parses clean article markdown via Trafilatura.
- **High-DPI Statistical Charting**: Generates 300 DPI publication-grade charts (`bar`, `horizontal_bar`, `line`, `pie`, `donut`, `area`, `scatter`) with modern dark/light themes.
- **Publication-Grade PDF Reports**: Compiles synthesized findings into structured A4 PDF documents with custom typography, tables, and inlined visual charts saved directly to Downloads.

### 🛡️ 6. Self-Healing Sandbox & Dynamic Tool Synthesis
- **On-The-Fly Tool Creation**: Synthesizes new Python tools dynamically when FRIDAY encounters missing capabilities.
- **Isolated Subprocess Sandbox**: Runs synthesized tools in a sandboxed runtime, auto-installs missing dependencies via pip, catches exceptions, and iteratively debugs/heals the code until tests pass.
- **Live Tool Activation**: Dynamically registers newly validated tools directly into the live MCP Tool Bridge without restarting the server.

### 💾 7. Persistent Semantic Memory (SQLite + WAL + FTS5)
- Zero-config full-text semantic search using SQLite's native FTS5 engine with WAL mode concurrency (`PRAGMA journal_mode=WAL;`).
- Automatically stores, indexes, and retrieves user preferences, episodic memories, and session contexts without database lock contention.

### 🌐 8. Futuristic Cyberpunk Desktop HUD
- **3D Particle Hologram**: Interactive WebGL sphere with 2,200 particle vertices and audio-reactive sine displacement.
- **Concentric Gyroscopic Rings**: Tri-axial orbital rings with dynamic rotation and mouse parallax.
- **Real-Time Telemetry**: HUD metrics displaying active model, audio state, memory count, and WebSocket latency.

---

## 🏗️ Architecture & Component Flow

```mermaid
graph TD
    User([User Voice / Text]) -->|Audio Stream| VAD[Silero VAD v5]
    VAD -->|Speech Chunks| STT[Faster-Whisper STT]
    STT -->|Transcribed Text| EchoGate{Acoustic Echo Gate}
    EchoGate -->|Discard Reverb| Drop((Drop))
    EchoGate -->|Clean User Command| Core[FridayAgentCore Engine]

    Core <-->|Context & Facts| Memory[(SQLite + FTS5 Memory)]
    Core -->|Multi-Turn Reasoning| LLM{LLM Inference}
    LLM -->|Cloud <200ms| Groq[Groq Cloud API]
    LLM -->|Offline Local| Ollama[Ollama Local Daemon]

    Core -->|Tool Call| Bridge[MCP Tool Bridge]
    Bridge --> SystemTools[Desktop & System Tools]
    Bridge --> BrowserTools[Playwright Browser Agent]
    Bridge --> CodingTools[PowerShell & Code Exec]
    Bridge --> SearchTools[DuckDuckGo & Weather API]

    Core -->|Streaming Tokens| Aggregator[SentenceStreamAggregator]
    Aggregator -->|Sentence Chunks| TTS[Edge-TTS / Kokoro]
    TTS -->|Audio Output| Speaker([Speaker Playback])
    TTS -->|Playback Events| WS[FastAPI WebSocket]
    WS -->|Audio Reactive Waveform| HUD[React + Three.js 3D Globe]
```

---

## 🚀 Quick Start

### 1. Prerequisites
- **Windows 10 / 11**
- **Python 3.10+**
- **Node.js 18+** (for building the React HUD)
- *(Optional for Local LLM)*: **[Ollama](https://ollama.com/)** (`ollama run qwen2.5:1.5b` or `qwen2.5-coder:7b`)
- *(Optional for Cloud LLM)*: **[Groq Cloud API Key](https://console.groq.com/)**

### 2. Installation
```powershell
# Clone the repository
git clone https://github.com/thisisdarkstar/All-Rounder-Ai-Agent.git
cd All-Rounder-Ai-Agent

# Switch to the renewed open-stack branch
git checkout architecture-renewal-open-stack

# Create and activate virtual environment
python -m venv pyenv
.\pyenv\Scripts\activate

# Install backend dependencies
pip install -r requirements.txt

# Install frontend dependencies and build HUD
cd apps/desktop-ui
npm install
npm run build
cd ../..
```

### 3. One-Click Launch
Run the automated launcher:
```powershell
.\start.ps1
```

Or start specific modes manually:
```powershell
# Launch FastAPI Web Server & Full HUD (http://127.0.0.1:9999)
python main.py -w

# Launch Interactive Text CLI
python main.py -t

# Launch Standalone Voice Assistant (Silero VAD + Barge-In)
python main.py -v
```

---

## ⚙️ Configuration (`.env`)

Configure your parameters in `.env`:

```ini
# =============================================================================
# FRIDAY AI - Environment Configuration
# =============================================================================

# Default LLM Provider: 'ollama' or 'groq'
LLM_PROVIDER=ollama
LLM_MODEL=qwen2.5:1.5b
LLM_ENDPOINT=http://localhost:11434/v1

# Groq Cloud Configuration
GROQ_API_KEY=gsk_your_groq_api_key_here
GROQ_MODEL=openai/gpt-oss-120b

# Local Models Configuration
CODING_MODEL=qwen2.5-coder:7b
VISION_MODEL=qwen3-vl:2b

# Voice & Audio
TTS_PROVIDER=edge
TTS_DEFAULT_VOICE=aria
VAD_CONFIDENCE_THRESHOLD=0.5

# Server
PORT=9999
HOST=127.0.0.1
```

---

## 🧪 Verification & Test Suite

Run the full automated pytest suite covering all 20 integrated subsystems:

```powershell
.\pyenv\Scripts\activate
pytest tests/test_renewed_stack.py -v
```

```text
tests/test_renewed_stack.py::test_silero_vad_processing PASSED                     [  5%]
tests/test_renewed_stack.py::test_memory_store_lifecycle PASSED                    [ 10%]
tests/test_renewed_stack.py::test_mcp_bridge_manual_registration_and_execution PASSED [ 15%]
tests/test_renewed_stack.py::test_fastapi_server_endpoints PASSED                  [ 20%]
tests/test_renewed_stack.py::test_desktop_and_gui_tools PASSED                     [ 25%]
tests/test_renewed_stack.py::test_scheduler_and_reminders PASSED                   [ 30%]
tests/test_renewed_stack.py::test_search_and_weather_tools PASSED                  [ 35%]
tests/test_renewed_stack.py::test_file_management_tools PASSED                     [ 40%]
tests/test_renewed_stack.py::test_coding_and_terminal_tools PASSED                 [ 45%]
tests/test_renewed_stack.py::test_application_and_window_tools PASSED              [ 50%]
tests/test_renewed_stack.py::test_vision_screen_capture PASSED                     [ 55%]
tests/test_renewed_stack.py::test_autonomous_coding_engine_refactor PASSED         [ 60%]
tests/test_renewed_stack.py::test_system_health_diagnostics PASSED                 [ 65%]
tests/test_renewed_stack.py::test_hermes_tool_call_parsing PASSED                  [ 70%]
tests/test_renewed_stack.py::test_hermes_autonomous_skill_creation PASSED           [ 75%]
tests/test_renewed_stack.py::test_crawler_tools PASSED                             [ 80%]
tests/test_renewed_stack.py::test_friday_wake_word_detector PASSED                 [ 85%]
tests/test_renewed_stack.py::test_kokoro_tts_engine PASSED                         [ 90%]
tests/test_renewed_stack.py::test_vector_memory_store PASSED                       [ 95%]
tests/test_renewed_stack.py::test_streaming_voice_pipeline PASSED                  [100%]

======================== 20 passed, 1 warning in 8.02s ========================
```

---

## 📁 Repository Structure

```
All-Rounder-Ai-Agent/
├── apps/
│   └── desktop-ui/              # React 18 + Vite + Three.js 3D Cyber Globe HUD
│       ├── src/
│       │   ├── components/      # OrbVisualizer, ModelSelector, ChatDrawer
│       │   ├── App.tsx          # Full-screen HUD & Echo-Gating controller
│       │   └── index.css        # Cyberpunk glassmorphism design tokens
│       └── dist/                # Pre-built production bundle served by FastAPI
├── backend/
│   ├── agent/
│   │   └── core.py              # Multi-turn reasoning loop with Groq & Ollama
│   ├── memory/
│   │   └── store.py             # SQLite + FTS5 semantic memory store
│   ├── server/
│   │   ├── app.py               # FastAPI server, REST routes & static mounts
│   │   └── websocket_manager.py # WebSocket broadcasting & audio telemetry
│   ├── tools/
│   │   ├── mcp_bridge.py        # Model Context Protocol schema bridge
│   │   ├── registry.py          # Unified tool registry
│   │   ├── desktop.py           # Volume, brightness, battery, screenshots
│   │   ├── gui.py               # PyAutoGUI mouse, typing, clipboard
│   │   ├── files.py             # Safe filesystem ops & recursive search
│   │   ├── coding.py            # Sandboxed PowerShell & Python exec
│   │   ├── apps.py              # Windows app launcher & window manager
│   │   ├── scheduler.py         # APScheduler timers & Windows toasts
│   │   ├── search.py            # Multi-engine search & weather API
│   │   └── browser_agent.py     # Playwright autonomous browser agent
│   ├── voice/
│   │   ├── vad.py               # Silero VAD v5 32ms audio buffer processor
│   │   ├── streaming_pipeline.py# Pipecat sentence aggregator & audio player
│   │   └── engine.py            # Voice engine with full-duplex Barge-In
│   └── logging_config.py        # Multi-handler rotating logger (friday.log)
├── data/                        # Persistent SQLite database & audio cache
├── logs/                        # Rotating debug & agent execution traces
├── tests/                       # 20 integration test suites
├── main.py                      # Master CLI entrypoint (-w, -t, -v)
├── start.ps1                    # One-click Windows PowerShell starter
├── requirements.txt             # Open-source Python dependencies
└── README.md                    # Project documentation
```

---

## 🛡️ License

Distributed under the **MIT License**. See `LICENSE` for more information.
