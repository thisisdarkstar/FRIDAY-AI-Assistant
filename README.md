<div align="center">

<h1>
  <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=700&size=36&pause=1000&color=39C5BB&center=true&vCenter=true&width=500&lines=FRIDAY+AI" alt="FRIDAY AI" />
</h1>

<p><strong>Windows-first personal AI assistant - voice, automation, and local LLM in one.</strong></p>

<br/>

[![Platform](https://img.shields.io/badge/Platform-Windows-0078D6?style=for-the-badge&logo=windows&logoColor=white)]()
[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)]()
[![Flask](https://img.shields.io/badge/Flask-Backend-000000?style=for-the-badge&logo=flask&logoColor=white)]()
[![LLM](https://img.shields.io/badge/LLM-OpenAI_Compatible-412991?style=for-the-badge&logo=openai&logoColor=white)]()

<br/>

[![Voice](https://img.shields.io/badge/STT-faster--whisper-FF6B6B?style=flat-square&logo=apacheairflow&logoColor=white)]()
[![TTS](https://img.shields.io/badge/TTS-Piper_+_Edge-4ECDC4?style=flat-square&logo=soundcloud&logoColor=white)]()
[![Automation](https://img.shields.io/badge/Automation-pyautogui_+_Playwright-45B7D1?style=flat-square&logo=robotframework&logoColor=white)]()
[![Vision](https://img.shields.io/badge/Vision-Screen_Understanding-FFA07A?style=flat-square&logo=opencv&logoColor=white)]()
[![DOM](https://img.shields.io/badge/Browser-CDP_Automation-F7DF1E?style=flat-square&logo=googlechrome&logoColor=black)]()

</div>

---

FRIDAY is a Windows-first personal AI assistant with voice input, local-first text-to-speech, browser/app-window shells, tool execution, search/download workflows, and a separate coding agent pipeline.

---

## Table of Contents

- [Table of Contents](#table-of-contents)
- [Screenshots](#screenshots)
- [What it does](#what-it-does)
- [Runtime modes](#runtime-modes)
- [Voice pipeline](#voice-pipeline)
- [Core capabilities](#core-capabilities)
  - [System and desktop control](#system-and-desktop-control)
  - [Search and download](#search-and-download)
  - [Weather](#weather)
  - [Reminders and timers](#reminders-and-timers)
  - [User profile and memory](#user-profile-and-memory)
  - [Screenshots, clipboard, and automation](#screenshots-clipboard-and-automation)
  - [DOM browser automation](#dom-browser-automation)
  - [App-context workflows](#app-context-workflows)
  - [Vision screen understanding](#vision-screen-understanding)
  - [Coding agent](#coding-agent)
- [Observability and logs](#observability-and-logs)
- [Setup](#setup)
  - [Prerequisites](#prerequisites)
  - [Installation](#installation)
  - [Recommended models](#recommended-models)
  - [Quick Start](#quick-start)
  - [LLM configuration](#llm-configuration)
  - [TTS configuration](#tts-configuration)
  - [Coding-agent configuration](#coding-agent-configuration)
- [API surface](#api-surface)
  - [System and command endpoints](#system-and-command-endpoints)
  - [Screenshot endpoints](#screenshot-endpoints)
  - [Search and result endpoints](#search-and-result-endpoints)
  - [Voice and TTS endpoints](#voice-and-tts-endpoints)
  - [Settings endpoints](#settings-endpoints)
- [Project structure](#project-structure)
- [Tests](#tests)
- [Troubleshooting](#troubleshooting)
  - [LLM not responding](#llm-not-responding)
  - [Voice mode is not hearing commands](#voice-mode-is-not-hearing-commands)
  - [Assistant acting on its own TTS output](#assistant-acting-on-its-own-tts-output)
  - [TTS is silent](#tts-is-silent)
  - [Search or downloads fail](#search-or-downloads-fail)
  - [Reminders not firing](#reminders-not-firing)
  - [Weather queries not routing](#weather-queries-not-routing)
  - [User profile not persisting](#user-profile-not-persisting)
  - [Unexpected volume or brightness changes](#unexpected-volume-or-brightness-changes)
  - [Clipboard commands fail](#clipboard-commands-fail)
  - [Tracing a broken request](#tracing-a-broken-request)
- [Contributing](#contributing)

---

## Screenshots

![Dashboard](docs/dashboard.png)
*Main dashboard - voice visualizer, command console, system controls, and quick-action toolbar*

![Activity & History](docs/activity-history.png)
*Activity panel - command history with responses, TTS voice selector, and system stats*

## What it does

**Voice & Input**
- 🎙️ Wake-word voice interaction (`"Friday"`) with separate wake and command STT runtimes
- ⌨️ Text mode, browser dashboard mode, and Chrome/Edge app-window mode
- 🔁 Follow-up phrase replay - saying "here also" or "same here" within 60 seconds replays the last action in the new context

**System Control**
- 🔊 Volume, brightness, lock, sleep, hibernate, shutdown, and restart
- 🪟 App launching/closing, window minimize/maximize/close/activate, and browser tab controls
- 🛡️ Guarded hardware actions - volume/brightness changes only run when explicitly requested

**Automation**
- 🖱️ Full GUI automation: type text, generate-and-type content (emails, essays), click/double-click/right-click, scroll, and OCR-based "click on element"
- 🌐 DOM browser automation via Playwright CDP - navigate, click, type, screenshot, evaluate JavaScript, and extract page text from a live Chrome/Edge window
- ⚡ App-context hotkey routing: 65 mapped commands across browser, VS Code, file explorer, media player, and terminal
- 💬 Contextual action feedback - "Copied.", "Paused the video.", "Undone." instead of generic confirmations

**Intelligence**
- 👁️ Vision screen understanding - describe the screen or a region, and locate UI elements by natural-language description
- 🔍 Web, image, file, video, news, and Wikipedia search with session-cached results
- 🌤️ Live weather queries via voice or text
- ⏰ Reminders and timers with Windows toast notifications and TTS alerts
- 🧠 Persistent user profile and memory recall across restarts

**Developer**
- 💻 Separate coding agent with plan/build modes and independent model configuration
- 📋 Styled in-dashboard confirm dialogs and toast notifications - no raw browser pop-ups
- 📊 Centralized rotating logs with request IDs across all runtime paths

## Runtime modes

```bash
# Text mode
.\pyenv\Scripts\python.exe main.py -t

# Voice mode
.\pyenv\Scripts\python.exe main.py -v

# Web dashboard only
.\pyenv\Scripts\python.exe main.py -w

# Desktop app-window mode (Chrome/Edge app window backed by Flask)
.\pyenv\Scripts\python.exe main.py -u
```

Notes:

- `-v` is the voice path and is the default if no mode flag is provided.
- `-u` currently launches the web dashboard in an app-style browser window.
- The Flask dashboard runs on `http://localhost:9999`.

## Voice pipeline

- Wake-word trigger: `"Friday"`
- STT backend: `faster-whisper`
- Browser/app-window voice input uses the browser Web Speech API (`en-IN` locale for Indian English) and sends normalized transcripts to Flask
- Voice activity detection: `webrtcvad`
- TTS: Piper first, optional Edge fallback
- Barge-in support: active speech can be interrupted by stop phrases
- TTS echo suppression: a rolling spoken-text buffer plus extended post-TTS ignore windows and acoustic echo cancellation priming prevent the assistant from acting on its own audio output
- STT resilience: exponential backoff restart loop, `audio-capture` transient error recovery, double-restart prevention, and a stale-session watchdog keep browser STT running without manual intervention
- The browser listener has a watchdog/restart loop for silent Web Speech stops and posts client-side STT diagnostics to the backend log
- Critical actions such as shutdown, restart, file deletion, and screenshot deletion require confirmation through a styled in-dashboard dialog
- STT watchdog pauses while a command utterance is in progress (`listeningForCommand`) to avoid killing the session mid-speech

The codebase uses separate environment controls for wake-word STT and command STT:

- `WAKE_STT_MODEL_SIZE`, `WAKE_STT_DEVICE`, `WAKE_STT_COMPUTE_TYPE`
- `COMMAND_STT_MODEL_SIZE`, `COMMAND_STT_DEVICE`, `COMMAND_STT_COMPUTE_TYPE`
- Fallbacks also exist through `STT_MODEL_SIZE`, `STT_DEVICE`, and `STT_COMPUTE_TYPE`

## Core capabilities

### System and desktop control

- Volume up/down/set, mute/unmute
- Brightness up/down/set
- Volume and brightness actions are filtered against the user's actual prompt before execution, which helps block LLM-hallucinated hardware changes
- Lock, sleep, hibernate, shutdown, restart
- App open/close
- Window minimize/maximize/close/activate
- Browser tab close/switch/open

### Search and download

- Multi-provider search with normalized results
- Supported kinds: `web`, `image`, `file`, `video`, `news`
- Providers used by the current code: DuckDuckGo and Bing, depending on search type
- Search results are cached in session memory so commands like `open result 1`, `download result 2`, and `more results` work across turns
- Downloads are validated for scheme, content type, extension, and max file size
- Default download folder: `~/Downloads/Friday`

### Weather

- Real-time weather queries: "what's the weather", "weather in London", "current temperature"
- Condition questions: "is it raining today", "will it be sunny tomorrow", "is it cold in Delhi"
- City is optional - omit it to use a default location or let the LLM handle resolution

### Reminders and timers

- Set timed reminders: "remind me to take medicine in 30 minutes", "remind me at 3pm to call John"
- Set countdown timers: "set a timer for 5 minutes", "start a timer for 90 seconds"
- List active reminders: "show my reminders", "what reminders do I have"
- Cancel reminders: "cancel my reminder", "cancel reminder call John"
- Reminders fire with Windows toast notifications (via `win10toast` with PowerShell fallback) plus spoken TTS alert
- Reminders are persisted to `data/reminders.json` and restored on startup so they survive restarts

### User profile and memory

- Persistent preferences stored in `data/user_profile.json` and injected into the assistant's system prompt
- Teach the assistant facts: "remember my name is Chirag", "remember my city is Mumbai", "save my preferred browser is Chrome"
- Remove stored facts: "forget my city", "clear my name"
- Recall recent conversation: "what did I say earlier", "what did we discuss recently"
- Search past interactions by topic: "what did I search for about Python", "did we talk about reminders"

### Screenshots, clipboard, and automation

- Take, list, open, delete, and bulk-delete screenshots
- Screenshot thumbnails and latest-screenshot lookup through the API
- Clipboard read/write/history and file copy/paste helpers
- Full GUI automation via `pyautogui`:
  - `type <text>` - types literal text into the focused window
  - `type <email/application/essay/paragraph> about <topic>` - generates content via LLM (with optional Wikipedia context) then pastes it via clipboard for speed and Unicode support
  - `write/compose/draft <email/application/letter> here` - generates polished prose and inserts it into the focused field
  - `write/type/paste <python code/script/function> here` - generates code with the coding model and inserts it into the focused editor without executing or saving
  - Ambiguous code requests like `write a python script` ask whether to paste at the cursor or create a script file; the file branch saves code without running it
  - `click` / `double click` / `right click` - at current cursor or given `x y` coordinates
  - `click on <element>` - takes a screenshot, OCR-scans it with pytesseract, and clicks the matched text; `double click on` and `right click on` variants also supported
  - `scroll up [N]` / `scroll down [N]` - scroll the focused window N steps (default 3)
  - Safe keyboard hotkeys and keys: `ctrl+c/v/x/z/y/a/f/s/n/t/w`, `ctrl+shift+t/esc`, `alt+tab`, `win+l/d`, `win+shift+s`, `space`, `enter`, `backspace`, `tab`, `shift+tab`, `esc`, `delete`, arrows, `home/end`, `page up/down`
  - All hotkey and media commands return contextual responses ("Copied.", "Paused the video.", "Saved.", "Showing desktop.") rather than generic confirmations
- Select-and-delete UI file flows
- Contradictory action pairs (e.g., browser back + browser forward in the same LLM response) are filtered before execution

### DOM browser automation

FRIDAY can connect to an existing Chrome or Edge browser window via Chrome DevTools Protocol (CDP) and automate it without moving the system pointer:

- Navigate to a URL (`browser_navigate`)
- Click a CSS or text selector (`browser_click`)
- Type into a focused element (`browser_type`)
- Take a screenshot of the current page (`browser_screenshot`)
- Evaluate arbitrary JavaScript (`browser_evaluate`)
- Extract visible page text (`browser_get_text`)
- Find a DOM element and return its bounding box (`browser_find_element`)

The CDP connection defaults to `http://localhost:9222`. Launch Chrome or Edge with `--remote-debugging-port=9222` to enable it.

### App-context workflows

`backend/agent/workflows/app_context.py` maps 65 natural-language commands to application-specific hotkeys via an `APP_COMMAND_MAP` dict keyed by `(app_tag, normalized_command)`. When the focused window is recognized, FRIDAY dispatches the matching hotkey sequence rather than a generic fallback.

Supported app contexts: browser, VS Code, file explorer, media player, terminal.

Example mappings:

- `(browser, new tab)` → `ctrl+t`
- `(vscode, open terminal)` → `` ctrl+` ``
- `(explorer, go up)` → `alt+up`
- `(media, play pause)` → `space`

### Vision screen understanding

Two tools in `backend/tools/screenshot.py` add vision-model screen comprehension:

- `describe_screen_with_vision(question=None, x=None, y=None, width=None, height=None)` - captures the full screen or a bounding-box region, encodes it as base64 PNG, and asks a vision LLM to describe it or answer a specific question
- `find_element_with_vision(description)` - asks a vision LLM to locate a UI element by natural-language description and returns normalized screen coordinates

Responses are cached for 10 seconds with a SHA256 key over the image bytes and prompt, so repeated queries on a static screen skip redundant LLM calls. Low-confidence locate results (below 0.75) are flagged for confirmation before any click action.

The vision model is configured separately with `VISION_MODEL` in `.env` and falls back to `LLM_MODEL` / `MODEL_NAME` if not set.

### Coding agent

The project includes a separate coding workflow in `backend/core/coding_agent.py`:

- `plan` mode: generates a structured markdown implementation plan
- `build` mode: generates code, runs it, attempts auto-fixes, and saves output
- Uses independent `CODING_*` environment variables so it can run on a different model than the main assistant

## Observability and logs

FRIDAY uses shared logging helpers in `backend/utils/friday_logging.py` so runtime paths write consistent, traceable logs.

- Main runtime log: `backend/logs/friday.log`
- Model classifier log: `backend/logs/model.log`
- Wake-word trigger log: `backend/logs/voice_trigger.log`
- Log files rotate by default to avoid unbounded growth
- Flask responses include `X-Request-ID`; the same ID appears in logs for that request
- Text and voice command loops also create request IDs so classifier, agent, dispatcher, and tool logs can be correlated
- Tool execution logs include tool name, category, success/failure, duration, and a short output/error preview
- Browser-side voice events are accepted through `/api/client-log`, so Web Speech errors, endings, and restart attempts appear in `backend/logs/friday.log`
- Exceptions in the main agent, Flask routes, LLM client, tool registry, system controls, screenshots, and voice trigger preserve stack traces

Logging environment variables:

- `FRIDAY_LOG_LEVEL` defaults to `INFO`
- `FRIDAY_LOG_MAX_BYTES` defaults to `5242880`
- `FRIDAY_LOG_BACKUP_COUNT` defaults to `5`
- `FRIDAY_LOG_CONSOLE` can be set to `1`, `true`, `yes`, or `on` to mirror logs to stderr

## Setup

### Prerequisites

- Windows is the primary target platform
- Python 3.10+
- A working microphone for voice mode
- LM Studio or another OpenAI-compatible local endpoint if you want local LLM inference
- Optional: Piper executable for local-first TTS
- Optional: Tesseract OCR binary for `click on <element>` automation - download from the [UB-Mannheim installer](https://github.com/UB-Mannheim/tesseract/wiki). If Windows refuses to extend `PATH` because it is too long, set `TESSERACT_CMD` in `.env` instead; the `pytesseract` Python wrapper is already in `requirements.txt`.

### Installation

**Step 1 - Create and activate the virtual environment:**

```bash
python -m venv pyenv
.\pyenv\Scripts\activate
```

**Step 2 - Upgrade pip, setuptools, and wheel:**

```bash
python -m pip install --upgrade pip setuptools wheel
```

**Step 3 - (Optional) Install PyTorch with CUDA 12.1 support for GPU-accelerated STT:**

```bash
pip install torch==2.4.1+cu121 torchvision==0.19.1+cu121 torchaudio==2.4.1+cu121 --index-url https://download.pytorch.org/whl/cu121
```

> Skip this step if you are running CPU-only. `faster-whisper` will still work without a GPU.

**Step 4 - Install dependencies:**

```bash
pip install -r requirements.txt
```

**Step 5 - (Optional) Install dev/test tooling:**

```bash
pip install -r requirements-dev.txt
```

### Recommended models

These are personally recommended models based on benchmarking across 6 models under LM Studio on a local machine. All candidates were tested under ≤3B parameters (to stay fast on CPU/integrated GPU) except the coding model.

**Intent/brain** - tested `qwen2.5-1.5b-instruct` and `qwen3-vl-2b-instruct` on a 15-task benchmark (easy/medium/hard), and a separate 75-task routing suite against Google Gemini Nano (the on-device model built into Chrome):

| Model | Intent score | Avg latency |
|---|---|---|
| `qwen2.5-1.5b-instruct` ✅ | **74/75 (98.7%)** | 635 ms |
| `qwen3-vl-2b-instruct` | 14/15 (93.3%) | 2279 ms |
| Google Gemini Nano (Chrome built-in) | 34/75 (45.3%) | 419 ms |

**Vision** - tested 4 models on a 14-task screen-understanding suite (OCR, element location, layout, dark mode, spatial reasoning):

| Model | Vision score | Avg latency |
|---|---|---|
| `qwen3-vl-2b-instruct` ✅ | **14/14 (100%)** | **1116 ms** |
| `mistralai/ministral-3-3b` | 14/14 (100%) | 8259 ms |
| `ministral-3b-instruct-2512` | 13/14 (92.8%) | 7454 ms |
| `smolvlm2-2.2b-instruct` | 11/14 (78.5%) | 3048 ms |

`qwen3-vl-2b` matches Ministral's vision accuracy but is **7.4× faster** on the same hardware.

**Coding** - `qwen3.5-9b-sushi-coder-rl` (a fine-tuned Qwen3.5-9B variant) is the personal recommendation for the coding agent. It handles plan/build mode, multi-language generation, and code auto-fix well at this parameter count.

**Summary**

| Role | Recommended model |
|---|---|
| Main brain (intent + commands) | `qwen2.5-1.5b-instruct` |
| Vision / screen understanding | `qwen3-vl-2b-instruct` |
| Coding agent | `qwen3.5-9b-sushi-coder-rl` |

> These are personal recommendations - any OpenAI-compatible model works. Larger models will be more accurate but slower; Google Gemini Nano (Chrome's built-in on-device model) was also tested but scored only 45% on the intent routing suite, making it unsuitable as a standalone brain for FRIDAY.

---

### Quick Start

The minimum to get the dashboard running with a local LLM:

1. Start LM Studio (or any OpenAI-compatible server) on `http://localhost:1234`
2. Copy `backend/.env.example` to `backend/.env` and set at minimum:

```env
LLM_ENDPOINT=http://localhost:1234/v1
LLM_MODEL=your-model-name
LLM_API_KEY=not-needed
TTS_PROVIDER=edge
```

3. Launch the web dashboard:

```bash
.\pyenv\Scripts\python.exe main.py -w
```

4. Open `http://localhost:9999` in your browser. For voice mode replace `-w` with `-v`.

---

### LLM configuration

The main assistant reads configuration from `.env`, preferring `backend/.env` first if present. A commented template is available at `backend/.env.example`.

Important variables:

| Variable | Description |
|---|---|
| `LLM_PROVIDER` | Provider tag (e.g. `lmstudio`, `openai`) |
| `LLM_ENDPOINT` | API base URL (default: `http://localhost:1234/v1`) |
| `LLM_MODEL` | Model name to request (default: `qwen2.5-1.5b-instruct`) |
| `LLM_API_KEY` | API key - use any string for local endpoints |
| `LLM_TEMPERATURE` | Sampling temperature |
| `LLM_MAX_TOKENS` | Max tokens per response |
| `LLM_TIMEOUT` | Request timeout in seconds |
| `VISION_MODEL` | Vision model for screen understanding; falls back to `LLM_MODEL` if not set |

### TTS configuration

| Variable | Description |
|---|---|
| `TTS_PROVIDER` | `piper` or `edge` |
| `TTS_DEFAULT_VOICE` | Default voice ID (default: `aria`) |
| `TTS_ENABLE_EDGE_FALLBACK` | Fall back to Edge TTS if Piper fails |
| `EDGE_TTS_RATE` | Speech rate for Edge TTS (e.g. `+10%`) |
| `PIPER_EXECUTABLE` | Path to the Piper binary |
| `PIPER_DATA_DIR` | Directory containing Piper voice models |
| `PIPER_DOWNLOAD_DIR` | Where to cache downloaded Piper models |
| `PIPER_SPEAKER_ID` | Speaker ID for multi-speaker models |
| `PIPER_TIMEOUT_SECONDS` | Piper synthesis timeout |

Voice catalog lives in `backend/utils/voices.py`. The default voice is `aria`.

### Coding-agent configuration

| Variable | Description |
|---|---|
| `CODING_PROVIDER` | Provider for the coding model |
| `CODING_MODEL` | Model used for code generation |
| `CODING_PLAN_MODEL` | Model used for plan-mode output |
| `CODING_API_KEY` | API key for the coding endpoint |
| `CODING_ENDPOINT` | Coding model base URL |
| `CODING_TEMPERATURE` | Sampling temperature |
| `CODING_MAX_TOKENS` | Max tokens per generation |
| `CODING_TIMEOUT` | Request timeout in seconds |
| `CODING_MAX_FIX_ATTEMPTS` | Auto-fix retry limit after a failed build |

## API surface

The Flask app is defined in `frontend/__init__.py` and serves the dashboard plus REST endpoints.

### System and command endpoints

- `GET /`
- `GET /api/system`
- `GET|POST /api/volume`
- `GET|POST /api/brightness`
- `POST /api/command`
- `POST /api/action/<action>`

### Screenshot endpoints

- `GET /api/screenshots`
- `GET /api/screenshots/<int:screenshot_index>/thumbnail`
- `POST /api/screenshots/<int:screenshot_index>/open`
- `POST /api/screenshots/<int:screenshot_index>/delete`
- `POST /api/screenshots/delete_all`
- `GET /api/screenshots/latest`

### Search and result endpoints

- `POST /api/search`
- `GET /api/results`
- `POST /api/results/<int:result_index>/open`
- `POST /api/results/<int:result_index>/download`

### Voice and TTS endpoints

- `POST /api/voice/process`
- `POST /api/voice/normalize`
- `GET /api/voice/status`
- `GET /api/health`
- `POST /api/client-log`
- `POST /api/tts`
- `POST /api/tts/stop`
- `POST /api/tts/barge-in`
- `GET /api/tts/status`
- `GET /api/voices`

### Settings endpoints

- `GET /api/settings`
- `POST /api/settings`

`GET /api/settings` returns `has_api_key` and `api_key_preview`, not the raw key. Posting a blank API key keeps the saved value; send `clear_api_key: true` to remove it.

## Project structure

```text
Friday-Assistant/
├── backend/
│   ├── agent/          # FRIDAY agent, tool dispatcher, workflows
│   ├── config/         # LLM and coding model config
│   ├── core/           # STT, TTS, voice runtime, LLM client, session memory
│   ├── tools/          # All executable tools (system, automation, search, etc.)
│   └── utils/          # Intent router, voice normalization, logging, prompts
├── frontend/
│   ├── routes/         # Flask API endpoints
│   ├── static/         # CSS and JS
│   └── templates/      # Dashboard HTML
├── tests/
├── data/               # Persistent storage (reminders, profile, history)
├── main.py
├── requirements.txt
└── requirements-dev.txt
```

## Tests

Current test modules include coverage for:

- Intent routing - comprehensive tests covering all 27 categories: system, volume/brightness, window, tab, screenshot, clipboard, files, search, download, automation (type/click/scroll/OCR), weather, reminders, memory recall, and adversarial/negation cases
- Agent/brain alignment
- Tool dispatcher memory behavior
- Search and downloader tools
- STT/TTS utilities
- Voice normalization, runtime, and API flows
- Coding-agent behavior
- Browser automation - CDP connection, navigation, click, type, screenshot, evaluate, and element-find tools
- App-context workflows - hotkey dispatch for all 5 app contexts across 65 command mappings
- Voice simulation fixtures - barge-in, destructive action confirmation, wake-phrase, and voice API flows
- Vision screen understanding - describe and find-element tools, caching, region validation, and intent routing
- Reminder lifecycle - create, list, cancel, restore, and toast notification flows
- Config API - settings endpoint read/write and API key masking
- LLM intent classification - routing accuracy and category coverage for the LLM classification layer

Run the suite with:

```bash
.\pyenv\Scripts\python.exe -m pytest
```

Useful focused checks after routing or tool changes:

```bash
.\pyenv\Scripts\python.exe -m pytest tests\test_clipboard_tools.py tests\test_friday_agent_brain_alignment.py tests\test_tool_dispatcher_memory.py tests\test_voice_api.py tests\test_intent_routing_comprehensive.py tests\test_llm_intent_classification.py
```

Focused checks for new capability areas:

```bash
.\pyenv\Scripts\python.exe -m pytest tests\test_browser_automation.py tests\test_app_context_workflows.py tests\test_vision_screen.py tests\test_reminder_lifecycle.py
```

## Troubleshooting

### LLM not responding

- Check that your configured endpoint is reachable
- For local mode, verify LM Studio or your OpenAI-compatible server is running
- Confirm `LLM_MODEL` and `LLM_ENDPOINT` in `.env`

### Voice mode is not hearing commands

- Check the microphone device and `MIC_DEVICE_INDEX`
- Try smaller CPU-friendly models for wake and command STT
- Confirm `faster-whisper` and `sounddevice` installed correctly
- In `-u` app-window mode, Chrome/Edge Web Speech can end without a backend crash; the frontend now restarts it with exponential backoff and logs `stt_*` client events through `/api/client-log`
- If app-window STT still appears stuck, toggle the voice panel or reload the app window, then check `backend/logs/friday.log` for `Client event=stt_error`, `stt_end`, or `stt_watchdog_stale`
- The browser STT runs in `en-IN` (Indian English) locale; if commands are being misheard, check `backend/utils/voice_normalization.py` - common mishear corrections are defined in `VOICE_ONLY_CORRECTIONS`
- Single-word commands (e.g. `click`, `type`, `scroll`) are only accepted if they appear in `ACTION_SINGLE_WORDS` in `backend/utils/voice_phrases.py`; add new single-word commands there if they are being silently dropped

### Assistant acting on its own TTS output

- The browser client suppresses TTS echo via a rolling spoken-text buffer and extended post-TTS ignore windows
- If the assistant still picks up its own voice, the `ignoreResultsUntil` windows in `app.js` can be lengthened (`stopTtsPlayback`, `resetRecognitionAfterTtsStop`)
- Browser mic capture uses non-ducking constraints; FRIDAY filters TTS echo in software instead of asking Chrome/Windows to suppress local audio
- App-window startup sets the current user's Windows Communications setting to "Do nothing" so opening the mic does not lower Spotify/YouTube/system audio. Set `FRIDAY_DISABLE_WINDOWS_AUDIO_DUCKING=0` to opt out.
- Extra browser `getUserMedia` mic streams for energy barge-in are disabled by default (`CONFIG.enableEnergyBargeIn = false`) because WebRTC-style capture can trigger ducking.

### TTS is silent

- If Piper is not installed or not configured, enable Edge fallback
- Verify `PIPER_EXECUTABLE` if using Piper
- Check the selected audio driver via `TTS_AUDIO_DRIVER`

### Search or downloads fail

- Search relies on live external providers and may fail if network access is blocked
- Downloads only allow `http` and `https`
- Large files are blocked by `DOWNLOAD_MAX_FILE_MB`

### Reminders not firing

- Reminders use `threading.Timer` - they only fire while the process is running
- Restored reminders from `data/reminders.json` are re-armed on startup via `restore_on_startup()` in `main.py`
- Toast notifications require `win10toast`; if it is not installed the PowerShell fallback is used automatically
- TTS alert requires the TTS pipeline to be running; in text mode you will still see a log entry

### Weather queries not routing

- The deterministic router handles common weather phrasings before the LLM; edge cases fall through to the LLM naturally
- The `weather` tool in `backend/tools/search.py` calls a free weather API - ensure network access is available

### User profile not persisting

- Preferences are saved to `data/user_profile.json`; ensure the `data/` directory is writable
- Use "remember my X is Y" phrasing for the deterministic route; complex phrasing falls through to the LLM
- To verify stored preferences, ask "what do you know about me" or check `data/user_profile.json` directly

### Unexpected volume or brightness changes

- Current routing should reject volume/brightness actions unless the prompt explicitly asks for them
- Check `backend/logs/friday.log` for `Filtered unsupported LLM action` and `[ToolDispatcher]` entries
- Use the request ID in the log line to follow the command from Flask/text/voice input through classifier and tool execution
- Check `backend/logs/model.log` when the issue looks like classifier output

### Clipboard commands fail

- Commands like `paste all the files here` should route to Ctrl+V automation, including common STT variants such as `file share`
- Commands like `select the files in here and delete them` route through the active UI as Ctrl+A followed by Delete
- Clipboard write/read/history tool results use a shared success/error shape so legacy handlers and the dispatcher can report failures without crashing

### Tracing a broken request

- For web/API requests, copy the `X-Request-ID` response header and search for it in `backend/logs/friday.log`
- For text or voice mode, search for `text-` or `voice-` request IDs in `backend/logs/friday.log`
- If classification looks wrong, compare the same request ID in `backend/logs/model.log`
- If wake-word behavior looks wrong, inspect `backend/logs/voice_trigger.log`

## Contributing

Bug reports and feature requests are welcome - open an issue on GitHub. When reporting a bug, include the relevant lines from `backend/logs/friday.log` and the `X-Request-ID` from the failing request if available.

> This project is primarily tuned for Windows desktop control flows. Non-Windows contributions are welcome but not the primary focus.
