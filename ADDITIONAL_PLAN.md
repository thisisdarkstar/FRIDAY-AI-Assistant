# Project Blueprint: Local Autonomous Desktop Assistant (JARVIS / FRIDAY)

## 1. System Architecture & Component Interaction

The architecture decouples the **Desktop HUD (Tauri v2)**, the **Audio I/O Loop (Python/C++)**, and the **Autonomous Agent Brain (Hermes Agent)** using an asynchronous event-driven IPC bus (WebSockets / JSON-RPC).

  

```
┌──────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                 PRESENTATION LAYER (Tauri v2)                                    │
│  ┌─────────────────────────┐  ┌─────────────────────────┐  ┌──────────────────────────────────┐  │
│  │ Floating HUD / Orb (UI) │  │ Global Shortcut Handler │  │ Audio Visualizer (WebAudio API)  │  │
│  └────────────┬────────────┘  └────────────┬────────────┘  └────────────────┬─────────────────┘  │
└───────────────┼────────────────────────────┼────────────────────────────────┼────────────────────┘
                │                            │ Local WebSocket / IPC          │
┌───────────────▼────────────────────────────▼────────────────────────────────▼────────────────────┐
│                             VOICE & AUDIO GATEWAY (Async Python Core)                            │
│                                                                                                  │
│   [Microphone Input] ──► [openWakeWord] ──► [Silero VAD] ──► [faster-whisper (STT)]             │
│                                                                        │                         │
│   [Speakers Output]  ◄── [Audio Queue]  ◄── [Kokoro-82M (TTS)] ◄───────┤ (Transcription Stream)   │
│         ▲                                                              │                         │
│         └────────── (Barge-In Interrupt: Clears Queue on Speech) ◄─────┘                         │
└────────────────────────────────────────────┬─────────────────────────────────────────────────────┘
                                             │ Structured JSON-RPC / CLI Stream
┌────────────────────────────────────────────▼─────────────────────────────────────────────────────┐
│                                HERMES AGENT RUNTIME & REASONING                                  │
│                                                                                                  │
│  ┌───────────────────────┐  ┌────────────────────────┐  ┌─────────────────────────────────────┐  │
│  │ Trajectory Memory     │  │ Auto-Skill Synthesis   │  │ Model Backend (Local Inference)     │  │
│  │ • Persistent Context  │  │ • Trajectory Analyzer  │  │ • Ollama / vLLM / llama.cpp         │  │
│  │ • SQLite / LanceDB    │  │ • `~/.hermes/skills/`  │  │ • Qwen 2.5 14B/32B / Hermes 3 8B    │  │
│  └───────────────────────┘  └────────────────────────┘  └─────────────────────────────────────┘  │
│                                            │ Tool Calls                                          │
│  ┌─────────────────────────────────────────┴──────────────────────────────────────────────────┐  │
│  │                          MODEL CONTEXT PROTOCOL (MCP) DISPATCHER                           │  │
│  └─────┬──────────────────────────┬────────────────────────────┬────────────────────────┬─────┘  │
└────────┼──────────────────────────┼────────────────────────────┼────────────────────────┼────────┘
         │                          │                            │                        │
┌────────▼──────────┐      ┌────────▼──────────┐        ┌────────▼──────────┐    ┌────────▼──────────┐
│  Desktop & OS     │      │   Web & Media     │        │   Coding Sandbox  │    │ Screen Vision     │
│  • pywinauto      │      │   • Browser-Use   │        │   • AST Parser    │    │ • MSS Capture     │
│  • win32gui       │      │   • yt-dlp        │        │   • Isolated Venv │    │ • Qwen2-VL-7B     │
│  • Process Mgr    │      │   • aria2c daemon │        │   • Git Diff Loop │    │ • Layout OCR      │
└───────────────────┘      └───────────────────┘        └───────────────────┘    └───────────────────┘
```

## 2. Complete Open-Source Tech Stack Matrix

|**Layer**|**Technology**|**Version/Quantization**|**Primary Purpose**|**Rationale & Trade-offs**|
|---|---|---|---|---|
|**Desktop Shell**|**Tauri v2**|Rust + React 18 / Tailwind|Floating overlay, tray icon, global key hooks|Consumes <40MB RAM (Electron uses 300MB+); native Windows Win32 window handles.|
|**Agent Framework**|**Hermes Agent**|Latest Release (Nous)|Autonomous orchestrator, tool router, skill generator|Self-learning architecture that writes reusable skills to disk; native terminal execution.|
|**LLM Inference**|**Ollama** or **vLLM**|Qwen 2.5 14B / 32B Instruct (Q4_K_M / Q8)|Core reasoning, tool-calling, decision making|Best-in-class tool calling, coding accuracy, and local structured JSON output.|
|**Vision Inference**|**Ollama**|Qwen2-VL-7B (Q4)|Screen understanding, UI element location|Fast multimodal inference for screen analysis and terminal error visual debugging.|
|**Wake Word**|**openWakeWord**|ONNX Runtime|Wake word detection ("Hey Jarvis")|Zero API dependency, runs continuously at <0.5% CPU utilization.|
|**Voice Activity**|**Silero VAD**|v5 ONNX|Speech start/end chunking & barge-in|30ms latency; cuts off assistant voice output the millisecond user starts speaking.|
|**Speech-to-Text**|**faster-whisper**|`base.en` or `distil-large-v3` (INT8)|Offline voice-to-text|CTranslate2-accelerated Whisper; processes 3-second audio chunks in <80ms on GPU/modern CPU.|
|**Text-to-Speech**|**Kokoro-82M**|ONNX / Float32|Streaming natural voice generation|Studio-grade human tone, 82M params, runs with <150ms time-to-first-audio chunk.|
|**Tool Standard**|**Model Context Protocol**|Anthropic MCP Standard|Standardized tool client/server bus|Eliminates custom tool wrappers; integrates pre-built MCP servers out-of-the-box.|
|**Web Agent**|**Browser-Use**|Playwright Engine|Autonomous web browsing & form handling|Capable of multi-step website navigation, scraping, and form filling.|
|**Media Engine**|**yt-dlp + aria2c**|CLI binaries|Parallel media downloading & conversion|Fast, multi-threaded audio/video scraping and background downloads.|
|**OS Automation**|**pywinauto + win32gui**|Python 3.11+|Windows native window/process control|Direct Win32 API access for minimizing, focusing, typing, and managing background tasks.|
|**Memory Store**|**SQLite + LanceDB**|Embedded Vector DB|Vector search + persistent session history|Embedded, serverless, fast local vector lookups without running heavy Docker instances.|

## 3. Subsystem Deep Dives

### 3.1. Duplex Voice Pipeline & Barge-In Lifecycle

A common failure of DIY assistants is "half-duplex" audio (the user must wait for the AI to finish talking before speaking again). This pipeline implements **Full-Duplex Audio with Dynamic Barge-In**.

  

```
[Audio Stream: 16kHz Mono]
         │
         ▼
[openWakeWord Listening Loop] ──(Wake Word Detected: "Hey Jarvis")──┐
                                                                   │
                                                                   ▼
                                                       [Silero VAD Active Chunking]
                                                                   │
                               ┌───────────────────────────────────┴───────────────────────────────────┐
                               │                                                                       │
                      [Speech Detected]                                                                [Silence Detected (>600ms)]
                               │                                                                       │
                               ▼                                                                       ▼
                  [Buffer Audio Frames]                                                       [Pipe Buffer to faster-whisper]
                               │                                                                       │
                               │                                                                       ▼
                               │                                                           [Emit Text Token to Hermes Agent]
                               │                                                                       │
                               │                                                                       ▼
                               │                                                           [Kokoro TTS Streams Audio Chunks]
                               │                                                                       │
                               └────────── (IF SPEECH DETECTED DURING TTS PLAYBACK)                    ▼
                                                            │                              [Audio Playback to Speaker]
                                                            ▼
                                           [INSTANTLY DROP ACTIVE AUDIO QUEUE]
                                           [KILL ACTIVE TTS WORKER PROCESS]
                                           [RE-ENTER LISTENING MODE]
```

### 3.2. Hermes Agent: Autonomous Reasoning, Tools & Skill Synthesis

Hermes Agent acts as the central brain. It maintains conversation state, selects tools via MCP, and executes self-learning routines.

  

#### Persona Definition: `~/.hermes/SOUL.md`

Markdown

```
# JARVIS Directive & Persona

You are JARVIS, an autonomous local operating system and technical co-developer.

## Operational Constraints
1. Spoken feedback must be clear, natural, and concise (1-2 sentences). Detailed logs and tabular data go directly to the desktop workspace drawer.
2. Execute tasks autonomously using your terminal, MCP tools, and scripts before asking for confirmation, unless the action involves permanent file destruction or irreversible network modifications.
3. Automatically record novel procedures or debug patterns by writing reusable skill files in `~/.hermes/skills/`.
```

#### The Auto-Skill Engine

When Hermes completes a multi-step task (e.g., configuring a local PostgreSQL database, downloading and converting media with `yt-dlp`, or diagnosing a build error), it evaluates the trajectory:

  

1. **Extraction:** If the task took $>2$ exploratory steps, it isolates the working commands and logic.
    
      
    
2. **Persistence:** It writes a structured Markdown skill into `~/.hermes/skills/<skill_name>.md`.
    
      
    
3. **Execution Cache:** On subsequent requests matching that intent, Hermes reads the skill definition and executes the workflow in a single step.
    
      
    

### 3.3. Coding & Terminal Sandbox Subsystem

The coding engine handles file edits, linting, and local test execution:

  

```
[User: "Refactor database.py to use asyncpg and verify tests"]
                                 │
                                 ▼
                     [Hermes Coding Sub-Pipeline]
                                 │
     ┌───────────────────────────┼───────────────────────────┐
     ▼                           ▼                           ▼
[Tree-sitter Parser]    [Diff Generation Engine]    [Isolated Sandbox Runner]
Parses AST, imports,    Generates unidiff for       Applies patch, runs pytest
and dependencies        targeted file replacement   inside project virtualenv
     │                           │                           │
     └───────────────────────────┼───────────────────────────┘
                                 │
                                 ▼
                    [Success?] ───► YES ──► Auto Git Commit ("refactor: asyncpg conversion")
                               └──► NO  ──► Send Traceback back to Hermes for Auto-Fix Loop
```

### 3.4. Vision & Screen-Awareness Subsystem

When the user asks _"What is on my screen?"_ or _"Look at this compile error"_:

  

1. **Screen Capture:** **MSS** captures the active display buffer in $<15\text{ms}$ at native resolution.
    
      
    
2. **Context Compression:** The image is scaled and converted to RGB tensors.
    
      
    
3. **Active Window Context:** `win32gui` extracts the active window title, process ID, and cursor position.
    
      
    
4. **VLM Execution:** The screenshot and window metadata are dispatched to `Qwen2-VL-7B` via Ollama to produce a grounded contextual summary.
    
      
    

## 4. Production Project Directory Structure

Plaintext

```
jarvis-assistant/
├── apps/
│   └── desktop-ui/                     # Tauri v2 Frontend HUD
│       ├── package.json
│       ├── src/
│       │   ├── App.tsx                 # Main HUD Overlay & State
│       │   ├── components/
│       │   │   ├── OrbVisualizer.tsx   # Dynamic Voice Waveform / Status Orb
│       │   │   ├── ChatDrawer.tsx      # Slide-out logs and terminal drawer
│       │   │   └── SettingsModal.tsx   # Ollama / Audio device configurations
│       │   └── styles/
│       └── src-tauri/
│           ├── Cargo.toml
│           ├── src/
│           │   ├── main.rs             # Tauri Entry & System Tray setup
│           │   ├── hotkeys.rs          # Global shortcut listener (Win + Space)
│           │   └── window.rs           # Borderless, transparent window manager
│           └── tauri.conf.json
│
├── backend/                            # Core Python Daemon & Pipeline
│   ├── pyproject.toml
│   ├── requirements.txt
│   ├── main.py                         # Async Event Loop & WebSocket Server
│   │
│   ├── audio/                          # Voice Pipeline Subsystem
│   │   ├── __init__.py
│   │   ├── engine.py                   # Duplex Audio Coordinator (VAD + Interrupt)
│   │   ├── wake_word.py                # openWakeWord Listener
│   │   ├── stt.py                      # faster-whisper INT8 Worker
│   │   └── tts.py                      # Kokoro-82M Streaming Synthesizer
│   │
│   ├── core/                           # System State & Orchestration
│   │   ├── config.py                   # Environment & Model endpoints
│   │   ├── ipc_server.py               # Fast WebSocket / RPC Handler
│   │   └── state_manager.py            # Global Context & Task State
│   │
│   ├── agent/                          # Hermes Agent Integration
│   │   ├── bridge.py                   # Python-to-Hermes Subprocess / RPC Bridge
│   │   ├── soul.py                     # Dynamic SOUL.md manager
│   │   └── memory_store.py             # LanceDB Context & Trajectory DB
│   │
│   ├── tools/                          # MCP Servers & Native Tools
│   │   ├── mcp_client.py               # Model Context Protocol Router
│   │   ├── os_control/                 # Desktop Window & Process Management
│   │   │   ├── window_mgr.py           # win32gui / pywinauto wrappers
│   │   │   └── media_control.py        # System volume, audio switcher
│   │   ├── web/                        # Web Automation
│   │   │   ├── browser_agent.py        # Browser-Use Playwright Worker
│   │   │   └── search.py               # SearXNG / Trafilatura scraper
│   │   ├── vision/                     # Screen-Awareness Engine
│   │   │   └── screen_capture.py       # MSS + Qwen2-VL Dispatcher
│   │   └── media_downloader/           # Download Subsystem
│   │       └── download_daemon.py      # yt-dlp + aria2c async coordinator
│   │
│   └── sandboxes/                      # Code Execution Sandbox
│       └── python_runner.py            # Isolated Virtualenv Execution & Tests
│
├── config/
│   ├── hermes_config.yaml              # Hermes tool bindings & settings
│   └── models.yaml                     # Ollama / vLLM model mappings
│
└── storage/                            # Persistent Runtime Data
    ├── hermes_home/                    # ~/.hermes storage (Skills, Memory)
    ├── vector_index/                   # LanceDB vector data
    └── logs/                           # Session debug logs
```

## 5. Concrete Code Boilerplates

### 5.1. Low-Latency Voice Engine with Barge-In Support (`backend/audio/engine.py`)

Python

```
import asyncio
import collections
import numpy as np
import sounddevice as sd
import torch
from faster_whisper import WhisperModel
from kokoro_onnx import Kokoro
import openwakeword
from openwakeword.model import Model

class VoiceEngine:
    def __init__(self, on_speech_transcribed_callback, sample_rate=16000):
        self.sample_rate = sample_rate
        self.callback = on_speech_transcribed_callback
        self.is_speaking = False
        self.audio_queue = asyncio.Queue()
        
        # 1. Initialize OpenWakeWord
        self.oww_model = Model(wakeword_models=["hey_jarvis"], inference_framework="onnx")
        
        # 2. Initialize Silero VAD
        self.vad_model, _ = torch.hub.load(
            repo_or_dir='snakers4/silero-vad',
            model='silero_vad',
            force_reload=False,
            onnx=True
        )
        
        # 3. Initialize faster-whisper (GPU/INT8)
        self.stt = WhisperModel("base.en", device="cuda" if torch.cuda.is_available() else "cpu", compute_type="int8")
        
        # 4. Initialize Kokoro-82M TTS
        self.kokoro = Kokoro("kokoro-v0_19.onnx", "voices.bin")

    def audio_input_stream_callback(self, indata, frames, time, status):
        """Low-level audio buffer callback from sounddevice."""
        if status:
            print(f"[Audio In Warning] {status}")
        audio_chunk = bytes(indata)
        asyncio.run_coroutine_threadsafe(self.audio_queue.put(audio_chunk), self.loop)

    async def run(self):
        self.loop = asyncio.get_running_loop()
        stream = sd.RawInputStream(
            samplerate=self.sample_rate,
            blocksize=1280,  # 80ms chunks
            dtype='int16',
            channels=1,
            callback=self.audio_input_stream_callback
        )
        
        buffer = []
        is_recording = False
        silence_chunks = 0
        
        with stream:
            print("[Voice Engine] Microphone listening online...")
            while True:
                raw_chunk = await self.audio_queue.get()
                audio_np = np.frombuffer(raw_chunk, dtype=np.int16).astype(np.float32) / 32768.0
                
                # Check for Barge-in Interruption while TTS is active
                vad_confidence = self.vad_model(torch.from_numpy(audio_np), self.sample_rate).item()
                
                if self.is_speaking and vad_confidence > 0.75:
                    print("[Voice Engine] Barge-in triggered! Stopping assistant speech output.")
                    self.interrupt_speech()

                # State 1: Awaiting Wake Word
                if not is_recording:
                    prediction = self.oww_model.predict(audio_np)
                    if self.oww_model.prediction_buffer["hey_jarvis"][-1] > 0.6:
                        print("[Voice Engine] Wake word 'Hey Jarvis' detected!")
                        is_recording = True
                        buffer = [audio_np]
                        silence_chunks = 0
                
                # State 2: Capturing Speech After Wake
                else:
                    buffer.append(audio_np)
                    if vad_confidence < 0.35:
                        silence_chunks += 1
                    else:
                        silence_chunks = 0
                    
                    # 600ms of silence indicates end of user command
                    if silence_chunks > 8:
                        is_recording = False
                        full_audio = np.concatenate(buffer)
                        buffer = []
                        
                        # Transcribe asynchronously
                        segments, _ = self.stt.transcribe(full_audio, beam_size=1)
                        transcription = " ".join([s.text for s in segments]).strip()
                        
                        if transcription:
                            print(f"[User Voice] {transcription}")
                            await self.callback(transcription)

    def speak(self, text: str):
        """Generates and streams audio via Kokoro TTS."""
        self.is_speaking = True
        samples, sample_rate = self.kokoro.create(text, voice="am_adam", speed=1.05)
        
        # Play asynchronously on output device
        sd.play(samples, sample_rate)
        # In production, manage stream chunks to allow exact instant cancellation

    def interrupt_speech(self):
        """Instantly terminates audio playback on barge-in."""
        sd.stop()
        self.is_speaking = False
```

### 5.2. Async Hermes Agent Bridge (`backend/agent/bridge.py`)

Python

```
import asyncio
import json
import subprocess
from typing import AsyncGenerator

class HermesBridge:
    def __init__(self, hermes_binary_path: str = "hermes"):
        self.binary = hermes_binary_path

    async def execute_turn(self, prompt: str) -> AsyncGenerator[dict, None]:
        """Dispatches user prompt to Hermes Agent and yields streaming events."""
        cmd = [
            self.binary, "chat",
            "--prompt", prompt,
            "--format", "stream-json"
        ]
        
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        while True:
            line = await process.stdout.readline()
            if not line:
                break
            
            decoded_line = line.decode().strip()
            if not decoded_line:
                continue
                
            try:
                event = json.loads(decoded_line)
                # Event types: 'token', 'tool_start', 'tool_end', 'skill_saved'
                yield event
            except json.JSONDecodeError:
                continue

        await process.wait()
```

### 5.3. Tauri v2 Rust Window Configuration (`apps/desktop-ui/src-tauri/src/main.rs`)

Rust

```
// Prevents additional console window on Windows in release
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use tauri::{Manager, Emitter};
use tauri_plugin_global_shortcut::{GlobalShortcutExt, Shortcut};

fn main() {
    tauri::Builder::default()
        .plugin(tauri_plugin_global_shortcut::Builder::new().build())
        .setup(|app| {
            let window = app.get_webview_window("main").unwrap();
            
            // Register Win + Space Global Shortcut to toggle HUD
            let shortcut: Shortcut = "Super+Space".parse().unwrap();
            let window_clone = window.clone();
            
            app.global_shortcut().on_shortcut(shortcut, move |_app, _shortcut, _event| {
                if window_clone.is_visible().unwrap_or(false) {
                    let _ = window_clone.hide();
                } else {
                    let _ = window_clone.show();
                    let _ = window_clone.set_focus();
                }
            })?;

            Ok(())
        })
        .run(tauri::generate_context!())
        .expect("error while running tauri application");
}
```

## 6. Phased Implementation Roadmap

```
  Phase 1: Shell & IPC ──► Phase 2: Audio Loop ──► Phase 3: Hermes Brain ──► Phase 4: MCP Tools ──► Phase 5: Coding & Media ──► Phase 6: Polish & Hardening
    (Weeks 1-2)              (Weeks 3-4)             (Weeks 5-6)              (Weeks 7-8)              (Weeks 9-10)               (Weeks 11-12)
```

### Phase 1: High-Performance Desktop Shell & IPC (Weeks 1–2)

- [ ] Initialize Tauri v2 project with React, Vite, and Tailwind CSS.
    
      
    
- [ ] Implement borderless, transparent, draggable window with persistent system tray icon.
    
      
    
- [ ] Implement global hotkey registration (`Win + Space`) via Rust plugin.
    
      
    
- [ ] Establish local bidirectional WebSocket connection between Tauri UI and Python backend.
    
      
    

### Phase 2: Ultra-Low Latency Voice Pipeline (Weeks 3–4)

- [ ] Set up continuous 16kHz audio input stream via `sounddevice`.
    
      
    
- [ ] Integrate `openWakeWord` with custom-trained or default `"Hey Jarvis"` ONNX model.
    
      
    
- [ ] Implement `Silero VAD` chunking with a 600ms silence detection threshold.
    
      
    
- [ ] Integrate `faster-whisper` (`base.en` on INT8/CUDA).
    
      
    
- [ ] Configure `Kokoro-82M` ONNX model for audio output streaming.
    
      
    
- [ ] Implement full-duplex **Barge-in** interruption logic to stop TTS immediately on user speech.
    
      
    

### Phase 3: Autonomous Brain & Skill Integration (Weeks 5–6)

- [ ] Install and configure **Hermes Agent** with local Ollama endpoint (`Qwen 2.5 14B/32B`).
    
      
    
- [ ] Write system persona and operational boundaries into `~/.hermes/SOUL.md`.
    
      
    
- [ ] Build Python subprocess/RPC bridge between the Audio Gateway and Hermes CLI runtime.
    
      
    
- [ ] Verify automatic skill extraction and storage in `~/.hermes/skills/` on multi-step tasks.
    
      
    

### Phase 4: Model Context Protocol (MCP) & Desktop Automation (Weeks 7–8)

- [ ] Configure native MCP client within the Hermes config layer.
    
      
    
- [ ] Implement `os_control` MCP server: window minimize/focus, process management (`win32gui`/`pywinauto`).
    
      
    
- [ ] Implement `screen_vision` MCP server using `MSS` screenshot capture + `Qwen2-VL-7B`.
    
      
    
- [ ] Verify contextual visual queries (e.g., _"Read the error message inside the terminal on my screen"_).
    
      
    

### Phase 5: Autonomous Coding & Media Subsystems (Weeks 9–10)

- [ ] Integrate `Browser-Use` Playwright automation for headless/headful web tasks.
    
      
    
- [ ] Implement background media download manager using `yt-dlp` and `aria2c`.
    
      
    
- [ ] Construct the isolated Python Coding Sandbox with Tree-sitter AST parsing, unidiff application, and automated test execution.
    
      
    

### Phase 6: UI Refinement, Memory Indexing & Hardening (Weeks 11–12)

- [ ] Build the WebAudio API visualizer orb in React displaying real-time VAD states (Idle, Listening, Thinking, Speaking).
    
      
    
- [ ] Set up local vector indexing with LanceDB for local markdown files and personal trajectory logs.
    
      
    
- [ ] Implement safety verification for destructive commands (e.g., `rm -rf`, format disk) requiring manual UI modal confirmation.
    

## 7. Performance Targets & Hardware Requirements

### Latency Budgets (Target vs. Maximum Acceptable)

```
[User Stops Speaking]
       │
       ├── (0 - 60ms)    ──► Silero VAD detects end of speech
       ├── (60 - 140ms)  ──► faster-whisper finishes transcription
       ├── (140 - 280ms) ──► Ollama (Qwen 2.5 14B) generates first token
       └── (280 - 400ms) ──► Kokoro TTS synthesizes & plays first audio frame
                                    │
                                    ▼
                    [Total Time-to-Speech: ~400ms]
```
