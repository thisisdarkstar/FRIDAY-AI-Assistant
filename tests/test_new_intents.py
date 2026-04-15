"""
Test the new intent variations we added
"""

import sys
sys.path.insert(0, "G:/Ai_Agents/python_ai_agent")
from backend.utils.prompts import preamble, FEWSHOTS
from openai import OpenAI

client = OpenAI(base_url="http://localhost:1234/v1", api_key="lm-studio", timeout=60)
model_name = "qwen2.5-3b-instruct"

TEST_QUERIES = [
    # Browser tabs
    ("close the current tab", "window close_browser_tab"),
    ("close this tab", "window close_browser_tab"),
    ("close tab", "window close_browser_tab"),
    
    # App switching - variations
    ("switch to chrome", "window switch_to_app chrome"),
    ("switch to edge", "window switch_to_app edge"),
    ("focus on chrome", "window switch_to_app chrome"),
    ("focus on edge", "window switch_to_app edge"),
    ("focus on brave", "window switch_to_app brave"),
    ("bring chrome to front", "window switch_to_app chrome"),
    ("bring brave to front", "window switch_to_app brave"),
    ("activate chrome", "window switch_to_app chrome"),
    
    # Play/Pause
    ("play", "automation press space"),
    ("pause", "automation press space"),
    ("play pause", "automation press space"),
    ("toggle play", "automation press space"),
]

print(f"Testing new intent variations with {model_name}")
print("=" * 70)

for query, expected in TEST_QUERIES:
    try:
        resp = client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "system", "content": preamble},
                *FEWSHOTS,
                {"role": "user", "content": query}
            ],
            temperature=0.0,
            max_tokens=30
        )
        result = resp.choices[0].message.content.strip()
        
        # Check if expected is in result
        result_lower = result.lower()
        is_correct = expected.lower() in result_lower
        
        status = "OK" if is_correct else "FAIL"
        print(f"[{status}] {query:30} -> expected: {expected:35} | got: {result[:40]}")
        
    except Exception as e:
        print(f"[ERROR] {query:30} -> {str(e)[:50]}")

print("=" * 70)