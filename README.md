<div align="center">

<h1>
  <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=700&size=36&pause=1000&color=39C5BB&center=true&vCenter=true&width=500&lines=FRIDAY+AI" alt="FRIDAY AI" />
</h1>

<p><strong>Modern, Open-Source Multi-Agent Assistant with Real-Time Voice, MCP Tools, and Dual Ollama / Groq Inference.</strong></p>

<br/>

[![Platform](https://img.shields.io/badge/Platform-Windows-0078D6?style=for-the-badge&logo=windows&logoColor=white)]()
[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)]()
[![FastAPI](https://img.shields.io/badge/FastAPI-Async_Core-009688?style=for-the-badge&logo=fastapi&logoColor=white)]()
[![MCP](https://img.shields.io/badge/Tools-MCP_Bridge-8A2BE2?style=for-the-badge)]()
[![LLM](https://img.shields.io/badge/LLM-Ollama_+_Groq-FF6B6B?style=for-the-badge&logo=openai&logoColor=white)]()

<br/>

[![VAD](https://img.shields.io/badge/VAD-Silero_v5-4ECDC4?style=flat-square)]()
[![STT](https://img.shields.io/badge/STT-faster--whisper-FF6B6B?style=flat-square)]()
[![Memory](https://img.shields.io/badge/Memory-SQLite_FTS5-45B7D1?style=flat-square&logo=sqlite&logoColor=white)]()
[![Scheduler](https://img.shields.io/badge/Scheduler-APScheduler-FFA07A?style=flat-square)]()
[![Browser](https://img.shields.io/badge/Browser-Playwright-2EAD33?style=flat-square&logo=playwright&logoColor=white)]()

</div>

---

## ⚡ Overview

**FRIDAY AI** is a production-grade, 100% open-source personal assistant built with an async-first architecture. It combines real-time voice interaction, barge-in speech interruption, persistent episodic memory, Model Context Protocol (MCP) tool execution, and dual local (Ollama) / cloud (Groq) reasoning.

---

## 🏗️ Architectural Foundations

| Subsystem | Technology | Key Capabilities |
|---|---|---|
| **Agent Reasoning** | `Ollama` / `Groq Cloud` | Async multi-turn loop, OpenAI function-calling schema, automated memory injection. |
| **Voice Activity Detection** | `Silero VAD v5` | 32ms low-latency audio chunk processing with rising-edge instant **Barge-In** cancellation. |
| **Speech-to-Text (STT)** | `faster-whisper` | Local INT8 CTranslate2 quantized transcription. |
| **Text-to-Speech (TTS)** | `edge-tts` | Async neural speech with real-time interruption on user speech onset. |
| **Tool Protocol** | `Model Context Protocol (MCP)` | Standardized tool registration, execution bridge, and dynamic OpenAI tool schema exporter. |
| **Memory & Facts Engine** | `SQLite + FTS5` | Zero-config full-text semantic search, conversation history, and user profile store. |
| **Background Scheduler** | `APScheduler` | Memory + SQLite job store, countdown timers, reminders, and Windows toast alerts. |
| **Web & Search** | `DuckDuckGo` + `Open-Meteo` | Privacy-focused web search and live global weather with zero API key dependencies. |
| **Browser Agent** | `Playwright CDP` | Autonomous web browsing, DOM interaction, clicking, typing, and page inspection. |
| **Server & Dashboard** | `FastAPI + WebSockets` | Ultra-fast ASGI dashboard server with real-time audio visualization and WebSocket telemetry. |

---

## 🚀 Quick Start

### 1. Prerequisites
- **Windows 10 / 11**
- **Python 3.10+**
- (Optional for Local LLM) **[Ollama](https://ollama.com/)** running locally (`ollama run qwen2.5:1.5b` or `hermes3`)
- (Optional for Cloud LLM) **[Groq API Key](https://console.groq.com/)** (`gsk_...`)

### 2. Installation
```powershell
# Clone and enter directory
git clone https://github.com/thisisdarkstar/All-Rounder-Ai-Agent.git
cd All-Rounder-Ai-Agent

# Switch to the renewed architecture branch
git checkout architecture-renewal-open-stack

# Create and activate virtual environment
python -m venv pyenv
.\pyenv\Scripts\activate

# Install modern open-source dependencies
pip install -r requirements.txt
```

### 3. Launching the Assistant

```powershell
# Launch FastAPI Web Dashboard (Default: http://localhost:9999)
python main.py -w

# Launch Interactive Text CLI
python main.py -t

# Launch Real-Time Silero VAD Voice Assistant
python main.py -v
```

---

## ⚙️ Configuration (`.env`)

Copy `.env.example` to `.env` or configure settings live directly in the dashboard UI:

```ini
# --- LLM INFERENCE ENGINE ---
# Local Ollama default:
LLM_PROVIDER=ollama
LLM_ENDPOINT=http://localhost:11434/v1
LLM_MODEL=qwen2.5:1.5b

# Groq Cloud configuration:
# LLM_PROVIDER=groq
# GROQ_API_KEY=gsk_your_groq_key_here
# GROQ_MODEL=openai/gpt-oss-120b

# --- SERVER ---
PORT=9999
HOST=127.0.0.1
```

---

## 🧪 Testing the Test Suite

Run the comprehensive pytest suite covering all renewed modules:

```powershell
.\pyenv\Scripts\activate
pytest tests/test_renewed_stack.py -v
```

```text
tests/test_renewed_stack.py::test_silero_vad_processing PASSED           [ 10%]
tests/test_renewed_stack.py::test_memory_store_lifecycle PASSED          [ 20%]
tests/test_renewed_stack.py::test_mcp_bridge_manual_registration_and_execution PASSED [ 30%]
tests/test_renewed_stack.py::test_fastapi_server_endpoints PASSED        [ 40%]
tests/test_renewed_stack.py::test_desktop_and_gui_tools PASSED           [ 50%]
tests/test_renewed_stack.py::test_scheduler_and_reminders PASSED         [ 60%]
tests/test_renewed_stack.py::test_search_and_weather_tools PASSED        [ 70%]
tests/test_renewed_stack.py::test_file_management_tools PASSED           [ 80%]
tests/test_renewed_stack.py::test_coding_and_terminal_tools PASSED       [ 90%]
tests/test_renewed_stack.py::test_application_and_window_tools PASSED    [100%]

============================= 10 passed in 5.13s ==============================
```

---

## 📜 Project Structure

```
All-Rounder-Ai-Agent/
├── backend/
│   ├── agent/
│   │   ├── core.py              # Async agent core with Ollama & Groq support
│   │   └── constants.py         # System prompts and default persona
│   ├── memory/
│   │   └── store.py             # SQLite + FTS5 full-text memory and preferences
│   ├── server/
│   │   ├── app.py               # FastAPI server and REST endpoints
│   │   └── websocket_manager.py # WebSocket connection manager & event broadcaster
│   ├── tools/
│   │   ├── mcp_bridge.py        # Model Context Protocol bridge & schema generator
│   │   ├── registry.py          # Unified tool aggregator
│   │   ├── desktop.py           # Volume, brightness, power, screenshots
│   │   ├── gui.py               # PyAutoGUI mouse, typing, clipboard
│   │   ├── files.py             # Safe filesystem read/write/list/search
│   │   ├── coding.py            # Sandboxed PowerShell & Python execution
│   │   ├── apps.py              # Windows app launcher & window manager
│   │   ├── scheduler.py         # APScheduler timers & toast notifications
│   │   ├── search.py            # DuckDuckGo search & Open-Meteo weather
│   │   └── browser_agent.py     # Playwright autonomous web agent
│   └── voice/
│       ├── vad.py               # Silero VAD v5 32ms audio buffer processor
│       └── engine.py            # Voice pipeline (VAD + faster-whisper + TTS + barge-in)
├── frontend/
│   ├── static/                  # Dashboard CSS, JavaScript, icons
│   └── templates/
│       └── index.html           # Modern dashboard template
├── tests/
│   ├── conftest.py              # Pytest safety fixtures
│   └── test_renewed_stack.py    # 10 integration test suites
├── data/                        # SQLite memory database and downloads
├── IMPLEMENTATION_PLAN.md       # Master renewal architecture plan
├── main.py                      # CLI entrypoint (-w, -t, -v)
└── requirements.txt             # Clean open-source dependencies
```
