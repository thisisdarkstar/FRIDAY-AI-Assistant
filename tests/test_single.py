import os, sys, time
from openai import OpenAI

# Load from actual prompts.py
sys.path.insert(0, "G:/Ai_Agents/python_ai_agent")
from backend.utils.prompts import preamble, FEWSHOTS

TEST_QUERIES = [
    # Open
    ("open chrome", "open"), ("open whatsapp", "open"), ("open the edge", "open"),
    ("open youtube", "open"), ("start spotify", "open"), ("launch notepad", "open"),
    # Close
    ("close chrome", "close"), ("close edge", "close"), ("close the notepad", "close"),
    ("close spotify", "close"),
    # System - volume
    ("set volume to 50", "system"), ("volume to 40", "system"), ("increase volume", "system"),
    ("louder", "system"), ("turn down volume", "system"), ("mute", "system"),
    ("maximum volume", "system"), ("full volume", "system"),
    # System - brightness
    ("set brightness to 30", "system"), ("brightness 50", "system"), ("brightness up", "system"),
    ("make it darker", "system"), ("dim the screen", "system"), ("maximum brightness", "system"),
    # System - power
    ("shutdown pc", "system"), ("restart computer", "system"), ("lock the screen", "system"),
    # Window - basic
    ("minimize window", "window"), ("maximize window", "window"), ("restore window", "window"),
    ("close window", "window"),
    # Window - tabs
    ("close browser tab", "window"), ("close this tab", "window"), ("close the current tab", "window"),
    ("next tab", "window"), ("previous tab", "window"), ("go to tab 2", "window"),
    ("open new tab", "window"),
    # Window - app switching
    ("switch to chrome", "window"), ("switch to edge", "window"),
    ("focus on chrome", "window"), ("focus on edge", "window"), ("focus on brave", "window"),
    ("bring chrome to front", "window"), ("activate chrome", "window"),
    ("minimize edge", "window"), ("minimize vscode", "window"), ("maximize chrome", "window"),
    # Screenshot
    ("take screenshot", "screenshot"), ("capture screen", "screenshot"), ("screenshot", "screenshot"),
    # Realtime
    ("what time is it", "realtime"), ("what is the date", "realtime"), ("what day is it", "realtime"),
    ("search for python", "realtime"), ("search python", "realtime"), ("look up weather", "realtime"),
    ("who is trump", "realtime"), ("what's the weather", "realtime"),
    # Google search
    ("search in google python", "google search"), ("search nvidia stock in google", "google search"),
    # General
    ("how are you", "general"), ("hello", "general"), ("what is python", "general"),
    ("explain quantum", "general"), ("tell me about AI", "general"),
    # Content
    ("write an email", "content"), ("write an essay", "content"),
    # Code
    ("create a python script", "code"), ("write code", "code"),
    # Play
    ("play taylor swift", "play"), ("resume music", "play"),
    ("play", "automation"), ("pause", "automation"), ("toggle play", "automation"),
    # Reminder
    ("reminder call mom at 5pm", "reminder"), ("set alarm for 7am", "reminder"),
    # Clipboard
    ("copy this text", "clipboard"), ("paste", "clipboard"), ("read clipboard", "clipboard"),
    # Files
    ("list files in downloads", "files"), ("list files in desktop", "files"), ("create folder", "files"),
    # Download
    ("download python guide pdf", "download"), ("download youtube video", "download"),
    # Automation
    ("click at center", "automation"), ("type hello", "automation"), ("press enter", "automation"),
]

# CHANGE MODEL HERE: qwen3-4b-instruct-2507, qwen2.5-3b-instruct, qwen2.5-1.5b-instruct
client = OpenAI(base_url="http://localhost:1234/v1", api_key="lm-studio", timeout=120)
model_name = "qwen3-4b-instruct-2507"

print(f"Testing {model_name}...")
print("=" * 70)

correct = total = total_time = 0

for query, expected in TEST_QUERIES:
    start = time.time()
    try:
        resp = client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "system", "content": preamble},
                *FEWSHOTS,
                {"role": "user", "content": query}
            ],
            temperature=0.0, max_tokens=30
        )
        elapsed = time.time() - start
        result = resp.choices[0].message.content.strip().lower()
        
        is_correct = expected.lower() in result
        if is_correct: correct += 1
        status = "OK" if is_correct else f"FAIL: {result[:45]}"
    except Exception as e:
        elapsed = time.time() - start
        status = f"ERROR: {str(e)[:30]}"
    
    total += 1
    total_time += elapsed
    print(f"{total:2}. {query:28} -> {status} ({elapsed:.2f}s)")

print("=" * 70)
print(f"ACCURACY: {correct}/{total} ({correct/total*100:.1f}%)")
print(f"AVG TIME: {total_time/total:.3f}s")