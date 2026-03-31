# FRIDAY AI - Personal Voice Assistant

FRIDAY is an all-rounder voice-operated AI agent capable of:
- Voice I/O (STT/TTS)
- Browsing, scraping, coding
- Opening/closing any apps
- System control (volume, brightness, etc.)
- And everything you can do on a computer

## Features

### Voice Commands
- **Wake Word**: Say "Friday" to activate
- Text mode available with `-t` flag
- Voice mode with `-v` flag

### System Controls
- Volume: "set volume to 50%", "increase volume", "decrease volume"
- Brightness: "set brightness to 80%", "increase brightness", "maximum brightness"
- Power: "shutdown", "restart", "lock", "sleep"

### App Management
- Open apps: "open chrome", "open whatsapp", "open notepad"
- Close apps: "close chrome", "close whatsapp"
- Multi-commands: "open chrome and whatsapp"

### Screenshots
- Take screenshot: "screenshot", "take a screenshot"
- Open last screenshot: "open the screenshot"
- Take and open: "screenshot and open it"
- Close screenshot: "close the screenshot" (closes image viewer)
- Delete screenshot: "delete the screenshot"
- List screenshots: "list screenshots"

### Camera
- Take a picture: "take a selfie", "take a picture", "take a pic"

### Other Commands
- Web search: "search for Python tutorials"
- Get time: "what's the time?"
- System info: "system info"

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

3. Start LM Studio and load a model (qwen2.5-1.5b-instruct recommended)

### Running

```bash
# Text mode
.\pyenv\Scripts\python.exe main.py -t

# Voice mode
.\pyenv\Scripts\python.exe main.py -v
```

## Project Structure

```
python_ai_agent/
├── main.py                 # Entry point
├── backend/
│   ├── agent/
│   │   └── friday_agent.py    # Main agent logic
│   ├── core/
│   │   ├── llm.py             # LLM integration
│   │   ├── stt.py             # Speech-to-text
│   │   └── tts.py             # Text-to-speech
│   ├── tools/
│   │   ├── apps.py            # App launcher/closer
│   │   ├── system.py           # Volume, brightness control
│   │   └── screenshot.py      # Screenshot tools
│   └── utils/
│       ├── prompts.py          # LLM prompts
│       └── voices.py           # TTS voice selection
└── pyenv/                     # Virtual environment
```

## Configuration

- **TTS Voice**: Edit `backend/utils/voices.py` to change voice
- **LLM Model**: Configure in LM Studio
- **Screenshots**: Saved to `backend/data/screenshots`

## Troubleshooting

### Voice not detecting
- Check microphone permissions
- Try adjusting VAD settings in `stt.py`

### LLM not responding
- Ensure LM Studio is running
- Check API endpoint configuration

### Apps not opening
- Add app aliases in `apps.py` if needed
