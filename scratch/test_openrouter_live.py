import asyncio
import os
import sys

sys.path.insert(0, os.path.abspath("."))
from backend.agent.core import friday_agent

async def test_live():
    print("Testing OpenRouter API with 'liquid/lfm-2.5-2.6b:free'...")
    friday_agent.configure_model(provider="openrouter", model_name="liquid/lfm-2.5-2.6b:free")
    res = await friday_agent.run_step("Hello, tell me 1 fun fact about space in 1 sentence.", history=[])
    print("\nResult from OpenRouter:")
    print("Success:", res.get("success"))
    print("Response:", res.get("response"))
    print("Latency:", res.get("latency_ms"), "ms")

if __name__ == "__main__":
    asyncio.run(test_live())
