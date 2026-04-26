# FRIDAY AI

FRIDAY is a Windows-first personal AI assistant with voice input, local-first text-to-speech, browser/app-window shells, tool execution, search/download workflows, and a separate coding agent pipeline.

## What it does

- Wake-word voice interaction with separate wake and command STT runtimes
- Text mode, browser dashboard mode, and Chrome/Edge app-window mode
- System controls for volume, brightness, lock, sleep, hibernate, shutdown, and restart
- App launching and closing
- Window and browser-tab controls
- Screenshots, clipboard actions, mouse/keyboard automation, and basic file tools
- Web, image, file, video, news, and Wikipedia search
- Safe download candidate resolution with file-type and size checks
- Shared session memory for recent searches, downloads, screenshots, and chat history
- Guarded hardware actions so volume/brightness changes only run when explicitly requested
- Centralized rotating logs with request IDs for text, voice, web, model, and tool execution paths
- A separate coding agent with plan/build modes and configurable coding-model settings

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
- The Flask dashboard runs on `http://localhost:5173`.

## Voice pipeline

- Wake-word trigger: `"Friday"`
- STT backend: `faster-whisper`
- Browser/app-window voice input uses the browser Web Speech API and sends normalized transcripts to Flask
- Voice activity detection: `webrtcvad`
- TTS: Piper first, optional Edge fallback
- Barge-in support: active speech can be interrupted by stop phrases
- The browser listener has a watchdog/restart loop for silent Web Speech stops and posts client-side STT diagnostics to the backend log
- Critical actions such as shutdown, restart, file deletion, and screenshot deletion require confirmation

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

### Screenshots, clipboard, and automation

- Take, list, open, delete, and bulk-delete screenshots
- Screenshot thumbnails and latest-screenshot lookup through the API
- Clipboard read/write/history and file copy/paste helpers
- Mouse click/move and keyboard typing/hotkey tools, including select-and-delete UI file flows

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

### Installation

```bash
python -m venv pyenv
.\pyenv\Scripts\activate
pip install -r requirements.txt
```

### LLM configuration

The main assistant reads configuration from `.env`, preferring `backend/.env` first if present.

Important variables:

- `LLM_PROVIDER`
- `LLM_MODEL`
- `LLM_API_KEY`
- `LLM_ENDPOINT`
- `LLM_TEMPERATURE`
- `LLM_MAX_TOKENS`
- `LLM_TIMEOUT`

Local defaults in code point at:

- Endpoint: `http://localhost:1234/v1`
- Model fallback: `qwen2.5-1.5b-instruct`

### TTS configuration

Important variables:

- `TTS_PROVIDER`
- `TTS_DEFAULT_VOICE`
- `TTS_ENABLE_EDGE_FALLBACK`
- `EDGE_TTS_RATE`
- `PIPER_EXECUTABLE`
- `PIPER_DATA_DIR`
- `PIPER_DOWNLOAD_DIR`
- `PIPER_SPEAKER_ID`
- `PIPER_TIMEOUT_SECONDS`

Voice catalog lives in `backend/utils/voices.py`. The default voice is `aria`.

### Coding-agent configuration

Important variables:

- `CODING_PROVIDER`
- `CODING_MODEL`
- `CODING_PLAN_MODEL`
- `CODING_API_KEY`
- `CODING_ENDPOINT`
- `CODING_TEMPERATURE`
- `CODING_MAX_TOKENS`
- `CODING_TIMEOUT`
- `CODING_MAX_FIX_ATTEMPTS`

## API surface

The Flask app is defined in `frontend/__init__.py` and serves the dashboard plus REST endpoints.

### System and command endpoints

- `GET /`
- `GET /api/system`
- `GET|POST /api/volume`
- `GET|POST /api/brightness`
- `POST /api/command`
- `GET /api/action/<action>`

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
- `POST /api/client-log`
- `POST /api/tts`
- `POST /api/tts/stop`
- `POST /api/tts/barge-in`
- `GET /api/tts/status`
- `GET /api/voices`

### Settings endpoints

- `GET /api/settings`
- `POST /api/settings`

## Project structure

```text
python_ai_agent/
├── main.py
├── backend/
│   ├── agent/
│   │   ├── friday_agent.py
│   │   └── tool_dispatcher.py
│   ├── config/
│   │   ├── llm_config.py
│   │   └── coding_config.py
│   ├── core/
│   │   ├── chatbot.py
│   │   ├── coding_agent.py
│   │   ├── llm.py
│   │   ├── model.py
│   │   ├── session_memory.py
│   │   ├── stt.py
│   │   ├── tts.py
│   │   └── voice_runtime.py
│   ├── tools/
│   │   ├── apps.py
│   │   ├── automation.py
│   │   ├── clipboard.py
│   │   ├── code.py
│   │   ├── downloader.py
│   │   ├── files.py
│   │   ├── registry.py
│   │   ├── screenshot.py
│   │   ├── search.py
│   │   ├── system.py
│   │   └── window.py
│   └── utils/
│       ├── friday_logging.py
│       ├── intent_router.py
│       ├── prompts.py
│       ├── voice_normalization.py
│       ├── voices.py
│       └── voice_trigger/
├── friday_gui/
├── frontend/
│   ├── __init__.py
│   ├── static/
│   └── templates/
├── tests/
├── data/
├── requirements.txt
└── .pyre_configuration
```

## Tests

Current test modules include coverage for:

- intent routing
- agent/brain alignment
- tool dispatcher memory behavior
- search and downloader tools
- STT/TTS utilities
- voice normalization, runtime, and API flows
- coding-agent behavior

Run the suite with:

```bash
.\pyenv\Scripts\python.exe -m pytest
```

Useful focused checks after routing or logging changes:

```bash
.\pyenv\Scripts\python.exe -m pytest tests\test_clipboard_tools.py tests\test_friday_agent_brain_alignment.py tests\test_tool_dispatcher_memory.py tests\test_voice_api.py tests\test_intent_routing_comprehensive.py
```

## Troubleshooting

### LLM not responding

- Check that your configured endpoint is reachable
- For local mode, verify LM Studio or your OpenAI-compatible server is running
- Confirm `LLM_MODEL` and `LLM_ENDPOINT` in `.env`

### Voice mode is not hearing commands

- Check the microphone device and `MIC_DEVICE_INDEX`
- Try smaller CPU-friendly models for wake and command STT
- Confirm `faster-whisper`, `sounddevice`, and `pyaudio` installed correctly
- In `-u` app-window mode, Chrome/Edge Web Speech can end without a backend crash; the frontend now restarts it and logs `stt_*` client events through `/api/client-log`
- If app-window STT still appears stuck, toggle the voice panel or reload the app window, then check `backend/logs/friday.log` for `Client event=stt_error`, `stt_end`, or `stt_watchdog_stale`

### TTS is silent

- If Piper is not installed or not configured, enable Edge fallback
- Verify `PIPER_EXECUTABLE` if using Piper
- Check the selected audio driver via `TTS_AUDIO_DRIVER`

### Search or downloads fail

- Search relies on live external providers and may fail if network access is blocked
- Downloads only allow `http` and `https`
- Large files are blocked by `DOWNLOAD_MAX_FILE_MB`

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

## Notes

- This repository is primarily tuned for Windows desktop control flows.
- Chat history is persisted through `backend/core/logs/Chatbot_history.json`.
- Classifier chat logs default to `backend/logs/ChatLog.json` unless `CHAT_LOG_PATH` is set.
- Application logs are written under `backend/logs/`.
