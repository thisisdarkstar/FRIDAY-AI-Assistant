"""
Multi-Intent Test - LENIENT (checks intent meaning, not exact format)
"""

import sys
sys.path.insert(0, "G:/Ai_Agents/python_ai_agent")
from backend.utils.prompts import preamble, FEWSHOTS
from openai import OpenAI

TEST_QUERIES = [
    # SAME TYPE - Multiple OPEN
    ("open chrome and open notepad", ["open", "chrome", "open", "notepad"]),
    ("open whatsapp and open youtube", ["open", "whatsapp", "open", "youtube"]),
    ("open edge, open spotify and open calculator", ["open", "edge", "open", "spotify", "open", "calculator"]),
    
    # SAME TYPE - Multiple CLOSE
    ("close chrome and close spotify", ["close", "chrome", "close", "spotify"]),
    ("close edge and close notepad", ["close", "edge", "close", "notepad"]),
    
    # SAME TYPE - Multiple SYSTEM
    ("set volume to 50 and set brightness to 30", ["volume", "50", "brightness", "30"]),
    ("increase volume and decrease brightness", ["increase", "volume", "decrease", "brightness"]),
    ("mute and lock the screen", ["mute", "lock"]),
    
    # SAME TYPE - Multiple WINDOW
    ("minimize window and close browser tab", ["minimize", "window", "close_browser_tab"]),
    ("next tab and close this tab", ["next", "tab", "close_browser_tab"]),
    ("switch to chrome and minimize edge", ["switch", "chrome", "minimize", "edge"]),
    ("maximize chrome and open new tab", ["maximize", "chrome", "new_tab"]),
    
    # MIXED - OPEN + CLOSE
    ("open chrome and close edge", ["open", "chrome", "close", "edge"]),
    ("open notepad and close spotify", ["open", "notepad", "close", "spotify"]),
    
    # MIXED - OPEN + SYSTEM
    ("open chrome and set volume to 50", ["open", "chrome", "volume", "50"]),
    ("set brightness to 30 and open youtube", ["brightness", "30", "open", "youtube"]),
    ("open spotify, increase volume", ["open", "spotify", "increase", "volume"]),
    
    # MIXED - WINDOW + SYSTEM
    ("minimize window and turn down volume", ["minimize", "window", "volume", "down"]),
    ("switch to chrome and mute", ["switch", "chrome", "mute"]),
    ("close browser tab and shutdown pc", ["close_browser_tab", "shutdown"]),
    
    # MIXED - SYSTEM + SCREENSHOT
    ("set volume to 50 and take screenshot", ["volume", "50", "screenshot"]),
    ("capture screen and set brightness to 100", ["screenshot", "brightness", "100"]),
    
    # MIXED - OPEN + SEARCH
    ("open youtube and search for weather", ["open", "youtube", "search", "weather"]),
    ("search python and open chrome", ["search", "python", "open", "chrome"]),
    
    # MIXED - Multi-category
    ("open chrome, close spotify and set volume to 50", ["open", "chrome", "close", "spotify", "volume", "50"]),
    ("minimize window and open notepad", ["minimize", "window", "open", "notepad"]),
    ("take screenshot and open youtube", ["screenshot", "open", "youtube"]),
    ("search for news and set volume to 80", ["search", "news", "volume", "80"]),
    
    # COMPLEX - 4+ intents
    ("open chrome, set volume to 50, close spotify and take screenshot", ["open", "chrome", "volume", "50", "close", "spotify", "screenshot"]),
    ("set brightness, mute, close browser tab and open new tab", ["brightness", "mute", "close_browser_tab", "new_tab"]),
]

# CHANGE MODEL HERE: qwen3-4b-instruct-2507, qwen2.5-3b-instruct, qwen2.5-1.5b-instruct
client = OpenAI(base_url="http://localhost:1234/v1", api_key="lm-studio", timeout=120)
model_name = "qwen2.5-1.5b-instruct"

print(f"MULTI-INTENT TEST - {model_name}")
print("=" * 90)

correct = total = 0

for query, expected_keywords in TEST_QUERIES:
    try:
        resp = client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "system", "content": preamble},
                *FEWSHOTS,
                {"role": "user", "content": query}
            ],
            temperature=0.0,
            max_tokens=60
        )
        result = resp.choices[0].message.content.strip().lower()
        
        all_found = all(kw.lower() in result for kw in expected_keywords)
        
        if all_found:
            correct += 1
            mark = "OK"
        else:
            missing = [kw for kw in expected_keywords if kw.lower() not in result]
            mark = "X"
    except Exception as e:
        mark = "E"
    
    total += 1
    print(f"[{mark}] {total:2}. {query[:60]}")

print("=" * 90)
print(f"MULTI-INTENT ACCURACY: {correct}/{total} ({correct/total*100:.1f}%)")