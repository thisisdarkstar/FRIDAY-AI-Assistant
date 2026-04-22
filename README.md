# FRIDAY AI - Personal Voice Assistant

FRIDAY is an all-rounder voice-operated AI agent capable of:
- Voice I/O (STT/TTS)
- Browsing, searching, downloading
- Opening/closing any apps
- System control (volume, brightness, etc.)
- And everything you can do on a computer

## Features

### Voice Commands
- **Wake Word**: Say "Friday" to activate
- Text mode: `python main.py -t`
- Voice mode: `python main.py -v` (default)
- Web UI mode: `python main.py -u` (Chrome browser)
- Electron mode: `python main.py -e`

### System Controls
- Volume: "set volume to 50%", "increase volume", "decrease volume", "mute", "unmute"
- Brightness: "set brightness to 80%", "increase brightness", "dim screen"
- Power: "shutdown", "restart", "lock", "sleep", "hibernate"

### Voice Confirmation (Critical Commands)
For dangerous commands like shutdown/restart, FRIDAY asks for voice confirmation:
- Say "yes", "yeah", "confirm", "do it", "proceed", etc. to confirm
- Say "no", "cancel", "never mind", etc. to cancel

Example:
1. "FRIDAY, shutdown" → "Confirm shutdown. Say yes to confirm."
2. "yes" → "Shutting down."
OR
2. "no" → "Cancelled."

### App Management
- Open apps: "open chrome", "open whatsapp", "open notepad"
- Close apps: "close chrome", "quit whatsapp", "exit edge"
- Multi-commands: "open chrome and whatsapp"

### Window Management
- Browser tabs: "close tab", "next tab", "previous tab", "go to tab 3"
- Window operations: "minimize", "maximize", "restore", "close window"
- App switching: "switch to chrome", "focus on edge", "bring whatsapp to front"
- App control: "minimize chrome", "maximize edge", "close spotify"

### Screenshots
- Take screenshot: "screenshot", "take a screenshot", "capture screen"
- Take and open: "screenshot and open it", "take a screenshot and open"
- Open latest: "open the screenshot", "open latest screenshot"
- List screenshots: "list screenshots", "show all screenshots"
- Delete: "delete screenshot", "delete all screenshots"
- Close viewer: "close screenshot"

### Search & Download (NEW)
- Generic search: "search python tutorial", "find cat images"
- Google search: "google search python", "search in google python"
- Bing search: "bing search python", "search in bing python"
- YouTube search: "youtube search funny cats" (opens in browser)
- Image search: "image search cat", "search images dog"
- File search: "file search pdf", "find python cheatsheet pdf"

#### Search Result Actions
- View result: "result 1", "open result 2", "open the first result"
- Pagination: "more results", "show more results"
- Download: "download result 1", "download the second result"
- After download: "open that" (opens downloaded file)

### Queries
- Time/Date: "what's the time?", "what day is it?"
- Weather: "what's the weather in London?"
- System info: "system info", "cpu usage", "battery status"
- Web search: "search for Python tutorials", "who is Elon Musk"
- Wikipedia: "who is Elon Musk", "what is Python"

## Setup

### Prerequisites
- Python 3.10+
- LM Studio (for local LLM)
- Required packages in pyenv

### Installation

1. Create and activate virtual environment:
```bash
python -m venv pyenv
.\pyenv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Start LM Studio and load a model:
   - Default: `qwen2.5-1.5b-instruct`
   - Ensure server is running at `http://localhost:1234/v1`

### Running

```bash
# Text mode
.\pyenv\Scripts\python.exe main.py -t

# Voice mode (default)
.\pyenv\Scripts\python.exe main.py -v

# Web UI mode
.\pyenv\Scripts\python.exe main.py -u

# Electron mode
.\pyenv\Scripts\python.exe main.py -e
```

## Project Structure

```
python_ai_agent/
├── main.py                     # Entry point (-t text, -v voice, -u UI, -e Electron)
├── backend/
│   ├── agent/
│   │   └── friday_agent.py     # Main agent logic
│   ├── core/
│   │   ├── llm.py              # LLM integration
│   │   ├── stt.py              # Speech-to-text (Whisper)
│   │   ├── tts.py              # Text-to-speech (edge-tts)
│   │   ├── model.py            # LLM decision classifier (brain)
│   │   ├── chatbot.py          # FridayBot standalone chatbot
│   │   └── coding_agent.py    # Code generation agent
│   ├── tools/
│   │   ├── apps.py             # App launcher/closer
│   │   ├── system.py           # Volume, brightness (pycaw)
│   │   ├── window.py           # Window management
│   │   ├── screenshot.py       # Screenshot tools
│   │   ├── search.py           # Web/image/file/video search
│   │   ├── downloader.py       # File downloader with clarification
│   │   ├── clipboard.py        # Clipboard operations
│   │   ├── automation.py       # Mouse/keyboard automation
│   │   └── code.py            # Code execution
│   ├── utils/
│   │   ├── intent_router.py    # Deterministic intent routing
│   │   ├── prompts.py           # LLM prompts & fewshots
│   │   ├── voices.py            # TTS voice selection (female only)
│   │   └── voice_normalization.py  # Voice input processing
│   ├── config/
│   │   └── llm_config.py       # LLM configuration
│   └── data/
│       ├── screenshots/        # Screenshot storage
│       └── tts_cache/          # TTS audio cache
├── frontend/
│   ├── __init__.py           # Flask API server
│   ├── templates/index.html    # Web UI
│   └── static/              # CSS, JS
├── electron/                 # Electron app
├── tests/                   # Test suite
│   ├── test_intents_comprehensive.py
│   ├── llm_benchmark*.py
│   └── ...
└── pyenv/                 # Virtual environment
```

## Configuration

- **TTS Voice**: Edit `backend/utils/voices.py` - 14 female voices available
- **LLM Model**: Configure in `backend/config/llm_config.py` or .env file
- **Voice STT Models**: Use `WAKE_STT_*` for wake-word listening and `COMMAND_STT_*` for command transcription
- **Edge TTS Speed**: Tune `EDGE_TTS_RATE` in `.env` if you want faster or slower speech
- **Screenshots**: Saved to `backend/data/screenshots`
- **Downloads**: Saved to `C:\Users\<user>\Downloads\Friday`
- **Intent Routing**: `backend/utils/intent_router.py` (deterministic regex)
- **LLM Prompts**: `backend/utils/prompts.py` (preamble + fewshots)

## API Endpoints (Web UI)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/command` | POST | Execute FRIDAY command |
| `/api/search` | POST | Execute search, returns structured JSON |
| `/api/results` | GET | Get cached search/download results |
| `/api/results/1/open` | POST | Open result #1 in browser |
| `/api/results/1/download` | POST | Download result #1 |
| `/api/screenshots` | GET | List screenshots |
| `/api/screenshots/<n>/thumbnail` | GET | Get screenshot thumbnail |
| `/api/system` | GET | System stats |
| `/api/tts` | POST | Text-to-speech |

## Voice Response Optimization

When using voice mode, FRIDAY gives short responses to avoid reading long lists:
- Search results: "Found 3 results. Check the screen to view them."
- Download options: "Found 3 options. Say download result 1, 2, or 3 to choose."

Text mode shows full detailed results.

## Troubleshooting

### LLM not responding
- Ensure LM Studio is running with model loaded
- Check API endpoint (default: `http://localhost:1234/v1`)
- Verify .env configuration

### Apps not opening
- Add app path aliases in `backend/tools/apps.py`

### Volume/Brightness not working
- Requires Windows audio API (pycaw)
- Run as administrator for system-wide control

### TTS not speaking
- Piper stays local-first, but voices without a configured Piper model rely on Edge fallback
- Check edge-tts is installed
- Verify audio output device is working

### Search not working
- Install ddgs: `pip install duckduckgo-search`
- Install beautifulsoup4: `pip install beautifulsoup4`

### Download issues
- For YouTube downloads, install yt-dlp: `pip install yt-dlp`