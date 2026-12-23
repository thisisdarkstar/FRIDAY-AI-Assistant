<div align="center">

# 🌌 F.R.I.D.A.Y. AI 2.0
### *Floating Desktop Companion, Low-Latency Voice & Autonomous Multi-Agent Assistant*

<br/>

[![Platform](https://img.shields.io/badge/Platform-Windows_10_%2F_11-0078D6?style=for-the-badge&logo=windows&logoColor=white)]()
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)]()
[![FastAPI](https://img.shields.io/badge/FastAPI-Async_Core-009688?style=for-the-badge&logo=fastapi&logoColor=white)]()
[![Electron](https://img.shields.io/badge/Desktop-Electron_Capsule_UI-47848F?style=for-the-badge&logo=electron&logoColor=white)]()
[![React](https://img.shields.io/badge/Frontend-React_18_%2B_Vite-61DAFB?style=for-the-badge&logo=react&logoColor=black)]()
[![MCP](https://img.shields.io/badge/Tools-248%2B_MCP_Tools-8A2BE2?style=for-the-badge)]()
[![LLM](https://img.shields.io/badge/Router-friday%3Av11--omni-FF6B6B?style=for-the-badge&logo=ollama&logoColor=white)]()

<br/>

[![AudioWorklet](https://img.shields.io/badge/Capture-16kHz_AudioWorklet_PCM-4ECDC4?style=flat-square)]()
[![STT](https://img.shields.io/badge/STT-faster--whisper_small.en-ee5253?style=flat-square)]()
[![TTS](https://img.shields.io/badge/TTS-Edge--TTS_%2B_Kokoro--82M-5f27cd?style=flat-square)]()
[![Memory](https://img.shields.io/badge/Memory-SQLite_WAL_%2B_FTS5-10ac84?style=flat-square&logo=sqlite&logoColor=white)]()
[![Scheduler](https://img.shields.io/badge/Scheduler-APScheduler_v3-ff6b6b?style=flat-square)]()
[![Browser](https://img.shields.io/badge/Browser-Playwright_CDP-2EAD33?style=flat-square&logo=playwright&logoColor=white)]()
[![Display](https://img.shields.io/badge/Display-Multi--Monitor_DPI_V2-00b894?style=flat-square)]()
[![Safety](https://img.shields.io/badge/Safety-Policy_%2B_Confirm_Gates-e17055?style=flat-square)]()

</div>

---

## ⚡ Overview

**FRIDAY AI 2.0** is a local-first autonomous Windows desktop assistant combining a **frameless floating Electron Capsule & Minimal Popup UI**, an **ultra-low-latency 16kHz AudioWorklet + `faster-whisper` (`small.en`) voice pipeline**, **session-locked sentence-streaming Edge-TTS / Kokoro-82M speech**, and **`friday:v11-omni`** neural routing across **248+ MCP tools**.

<div align="center">

| Floating Desktop Capsule | Expanded Smoked-Glass Popup |
| :---: | :---: |
| <img src="docs/assets/friday-capsule.jpg" alt="FRIDAY Floating Capsule" width="460"/> | <img src="docs/assets/friday-popup.jpg" alt="FRIDAY Minimal Popup" width="340"/> |

</div>

---

## 🌟 Core Capabilities

### 💊 1. Floating Electron Capsule, Minimal Popup & Tray Control
- **Compact Floating Capsule (`368 × 88` px)**: Frameless, transparent, always-on-top pill anchored at bottom-center with a live audio-reactive orb & 5-bar waveform (`idle`, `listening`, `thinking`, `speaking`), leaving the rest of your desktop 100% clickable.
- **Minimal Popup (`440 × 580` px) & Full HUD**: Click the orb/chevron or press **`Ctrl+Alt+F`** to expand chat history, text input, active timers, model selector, and 1-click workstation preset pills (`Coding`, `Research`, `Focus`, `D:\Projects`).
- **Native Launcher & System Tray**:
  - Launch silently with **`FRIDAY.exe`** (or from the Windows Start Menu) with zero console/PowerShell windows.
  - System tray menu for **Emergency Stop (`Ctrl+Shift+Esc`)**, **Show / Hide Capsule (`Ctrl+Alt+S`)**, **Toggle Popup (`Ctrl+Alt+F`)**, **Toggle Voice (`Ctrl+Alt+Space`)**, **Region-to-Ask (`Ctrl+Alt+A`)**, **Reload UI**, and **Quit FRIDAY** (cleanly stops both Electron and the Python backend).

### 🎙️ 2. Ultra-Low-Latency Voice Pipeline & Standby Wake Word
- **Zero-Transcoding Audio Capture (`PcmAudioWorklet.ts`)**: Streams 16kHz mono Int16 PCM directly on the Web Audio thread with a **3-frame pre-roll buffer (~350ms)** so opening syllables (`"Fri-day"`) are never clipped, packaged into an in-memory 44-byte RIFF WAV (`< 0.1ms`, zero `ffmpeg` subprocesses).
- **Push-to-Talk & Continuous Standby Mode**:
  - **Hold Mic** for 0ms-delay Push-to-Talk.
  - **Standby Wake-Word Gate**: Strictly ignores background speech until `"Friday"` / `"Hey Friday"` is spoken, then stays awake for a 12-second conversational window.
- **`faster-whisper` (`small.en`) + Anti-Hallucination**: Pre-warmed on startup with `hotwords`, `beam_size=2`, RMS silence gating, and `no_speech_prob` / phantom-phrase suppression.
- **Natural Studio TTS & Barge-In**: Intact sentence-boundary `edge-tts` synthesis with `Kokoro-82M` offline fallback, MD5 audio caching, and instant barge-in cancellation with speech bookmarking.

### 📁 3. Project Workspaces (`D:\Projects`) & Multi-Monitor Presets
- **Project Discovery & Creation** (`workspace.py`):
  - `"open project desktop llm in vscode"` / `"open workspace desktop llm in antigravity"` / `"in zed"` — fuzzy-matches folders in `D:\Projects` (`FRIDAY_PROJECTS_DIR`) and opens a new editor window (`code`, `agy`, `zed`, `cursor`, `windsurf`) directly inside the project.
  - `"create workspace my-new-app"` — creates `D:\Projects\my-new-app`, initializes `README.md` + `git init`, and launches your editor.
  - `"list projects"` — lists all projects in `D:\Projects`.
- **Layout Presets & Saved Profiles**: `arrange_workspace_preset` (`coding`, `research`, `dual_screen_coding`, `focus`), plus `save_workspace_profile`, `load_workspace_profile`, `list_workspace_profiles`, and `delete_workspace_profile`.

### 🛠️ 4. 248+ MCP Tools (Aligned with `friday:v11-omni`)
- **Productivity & Scheduling**: `calculate` (AST math & percentages), `take_note`, `list_notes`, `search_notes`, `set_timer`, `cancel_timer`, `pause_timer`, `resume_timer`, `set_alarm`, `cancel_alarm`, `set_reminder`.
- **System, Display & Power**: `set_volume`, `change_volume`, `mute_audio`, `set_brightness`, `change_brightness`, `increase_brightness`, `decrease_brightness`, `toggle_night_light`, `toggle_wifi`, `toggle_bluetooth`, `set_system_theme`, `minimize_all_windows`, `restore_all_windows`, `lock_workstation`, and **confirmation-gated** `shutdown_system`, `restart_system`, `sleep_system`, `hibernate_system`.
- **GUI & Semantic UIA**: `type_text` (atomic clipboard paste for corruption-free Windows 11 Notepad entry + automatic `Ctrl+N` new tab), `press_shortcut` (`select_all`, `copy`, `paste`, `cut`, `save`, `undo`, `redo`, etc.), `click_mouse`, `scroll_screen`, `click_ui_element_by_name`, `click_text_on_screen` (OCR).
- **Developer, Media & Integrations**: `git_quick_commit`, `docker_action`, `spotify_search`, `steam_action`, `obs_record`, `hue_lights`, `notion_create_task`, `slack_dm`, plus Playwright browser automation, Deep Research PDF reports, and SQLite WAL + FTS5 memory.

---

## 🚀 Quick Start

### 1. Prerequisites
- **Windows 10 / 11**
- **Python 3.10+**
- **Node.js 18+** (for Electron & React UI)
- **[Ollama](https://ollama.com/)** (`friday:v11-omni` / `friday:latest` — auto-started on launch if not running)
  - **Model (GGUF)**: [`ThisisDarkstar/friday-v11-omni-gguf`](https://huggingface.co/ThisisDarkstar/friday-v11-omni-gguf) (`ollama run hf.co/ThisisDarkstar/friday-v11-omni-gguf`)
  - **Dataset (`v11_blend`)**: [`ThisisDarkstar/friday-v11-tool-routing`](https://huggingface.co/datasets/ThisisDarkstar/friday-v11-tool-routing) (`40,798` train / `4,997` val)

### 2. Installation
```powershell
git clone https://github.com/thisisdarkstar/FRIDAY-AI-Assistant.git
cd FRIDAY-AI-Assistant

# Create and activate virtual environment
python -m venv venv
.\venv\Scripts\activate

# Install backend dependencies
pip install -r requirements.txt

# Install Electron/UI dependencies and build frontend
cd apps/desktop-ui
npm install
npm run build
cd ../..
```

### 3. Launch FRIDAY
- **Desktop / Start Menu (Recommended)**: Double-click **`FRIDAY.exe`** — starts silently with no console window and places FRIDAY in your system tray.
- **CLI Modes**:
  ```powershell
  .\venv\Scripts\python.exe main.py      # Server + Electron Capsule UI (default)
  .\venv\Scripts\python.exe main.py -t   # Interactive Text CLI
  .\venv\Scripts\python.exe main.py -v   # Standalone Voice Mode
  ```

### 4. Diagnostics & Compiling

**Run the health check CLI:**
```powershell
.\venv\Scripts\python.exe scripts\doctor.py
```

**Rebuild the React / Electron Desktop UI (`apps/desktop-ui/dist/`):**
```powershell
cd apps\desktop-ui
npm install
npm run build
cd ..\..
```

**Compile `FRIDAY.exe` from `scripts/FridayLauncher.cs`:**
```powershell
& "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe" `
  /target:winexe `
  /out:FRIDAY.exe `
  /win32icon:apps\desktop-ui\electron\friday.ico `
  /r:System.Windows.Forms.dll `
  scripts\FridayLauncher.cs
```

**Run the unit tests & offline desktop guard benchmark:**
```powershell
.\venv\Scripts\python.exe -m unittest tests\test_skydive_upgrades.py -v
.\venv\Scripts\python.exe scripts\bench_desktop.py
```

### Keyboard Shortcuts
| Shortcut | Action |
| :--- | :--- |
| **`Ctrl + Alt + Space`** | Global Voice Toggle |
| **`Ctrl + Alt + F`** | Expand / Collapse Minimal Popup |
| **`Ctrl + Alt + A`** | Region-to-Ask Screen Snip |
| **`Ctrl + Alt + S`** | Show / Hide Capsule |
| **`Ctrl + Shift + Esc`** | Emergency Stop (halts automation & releases held keys) |
| **Hold Mic Button** | Push-to-Talk (`0ms` silence wait) |

---

## ⚙️ Configuration (`.env`)

```ini
LLM_PROVIDER=ollama
LLM_MODEL=friday:v11-omni
ROUTER_MODEL=friday:v11-omni
OLLAMA_BASE_URL=http://127.0.0.1:11434/v1

TTS_PROVIDER=edge
TTS_DEFAULT_VOICE=en-GB-SoniaNeural
FRIDAY_WHISPER_MODEL=small.en
FRIDAY_PROJECTS_DIR=D:\Projects
FRIDAY_USE_ELECTRON=1
```

---

## 📁 Repository Structure

```
FRIDAY-AI-Assistant/
├── apps/
│   └── desktop-ui/
│       ├── electron/
│       │   ├── main.cjs             # Frameless transparent Capsule/Popup shell & Tray
│       │   ├── preload.cjs          # IPC bridge (UI mode, shortcuts, window controls)
│       │   ├── tray-icon.png        # System tray icon
│       │   └── friday.ico           # Windows launcher/app icon
│       ├── src/
│       │   ├── components/          # CapsuleBar, OrbVisualizer, ModelSelector, ChatDrawer
│       │   ├── voice/               # PcmAudioWorklet.ts, VoiceSessionController.ts, EchoDetector
│       │   ├── App.tsx              # Capsule / Popup / Full HUD state controller
│       │   └── index.css            # Transparent shell & Cyberpunk glassmorphism
│       └── dist/                    # Pre-built production bundle
├── backend/
│   ├── agent/                       # core.py, planner.py, task_controller.py, verifier.py, stream_guard.py
│   ├── memory/                      # SQLite WAL + FTS5 memory, workspace profiles & v11 refinement log
│   ├── server/                      # FastAPI app, app_window.py, policy.py, routers/
│   ├── tools/                       # 248+ MCP tools (workspace, productivity, dev_media, desktop, gui, uia, som, etc.)
│   ├── utils/                       # input_guard.py, screen_privacy.py, screen_diff.py, pii_redactor.py
│   └── voice/                       # faster-whisper STT, Edge-TTS (session-locked) / Kokoro-82M, barge-in
├── scripts/
│   ├── FridayLauncher.cs            # Source for native FRIDAY.exe launcher
│   ├── doctor.py                    # Self-check diagnostics CLI
│   └── bench_desktop.py             # Offline guard/privacy/SoM benchmark
├── FRIDAY.exe                       # 1-click native Windows launcher
├── main.py                          # Master entrypoint (Ollama safeguard + FastAPI + UI)
└── requirements.txt
```

---

## 🛡️ License

Distributed under the **MIT License**. See `LICENSE` for more information.
