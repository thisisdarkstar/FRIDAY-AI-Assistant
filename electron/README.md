# FRIDAY AI Electron Desktop

A smooth desktop GUI using Electron + the existing web dashboard.

## Setup

1. Install Node.js from https://nodejs.org
2. Open this folder in terminal
3. Run: `npm install`

## Run

```bash
# Start Flask backend
python ../main.py -w &

# In another terminal OR use the batch file:
start-friday.bat
```

## Or just run the web dashboard

```bash
python ../main.py -w
# Then open http://localhost:5173 in browser
```

The Electron wrapper connects to the Flask server running at localhost:5173.