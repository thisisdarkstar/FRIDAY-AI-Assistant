"""
FRIDAY Screen Vision & Multimodal Understanding Tool
Captures the current desktop screen or active window and analyzes it with vision LLMs.
"""

import base64
import io
import logging
import os
from typing import Any, Dict, Optional
from PIL import ImageGrab

logger = logging.getLogger(__name__)


def capture_screen_base64(max_dimension: int = 1024) -> str:
    """Capture current screen and return as optimized base64 JPEG string."""
    try:
        screenshot = ImageGrab.grab()
    except Exception as e:
        logger.debug(f"ImageGrab failed ({e}), creating virtual display image fallback.")
        from PIL import Image
        screenshot = Image.new("RGB", (800, 600), color=(20, 24, 33))

    # Scale down if needed for fast transmission
    w, h = screenshot.size
    if max(w, h) > max_dimension:
        ratio = max_dimension / max(w, h)
        new_size = (int(w * ratio), int(h * ratio))
        screenshot = screenshot.resize(new_size)

    buf = io.BytesIO()
    screenshot.save(buf, format="JPEG", quality=80)
    return base64.b64encode(buf.getvalue()).decode("utf-8")


async def analyze_screen(prompt: str = "Describe what is on the screen and identify any errors or key UI elements") -> Dict[str, Any]:
    """Capture screen and describe or diagnose it using a vision-capable LLM."""
    try:
        b64_image = capture_screen_base64()
        
        # Check if Groq API key is set for ultra-fast vision
        groq_api_key = os.getenv("GROQ_API_KEY", "").strip()
        provider = os.getenv("LLM_PROVIDER", "ollama").lower()

        if groq_api_key and groq_api_key != "your_groq_api_key_here":
            from groq import AsyncGroq
            client = AsyncGroq(api_key=groq_api_key)
            vision_model = "llama-3.2-11b-vision-preview"

            logger.info(f"Analyzing screen with Groq Vision ({vision_model})...")
            chat_completion = await client.chat.completions.create(
                model=vision_model,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{b64_image}"
                                }
                            }
                        ]
                    }
                ],
                temperature=0.2,
                max_completion_tokens=1024
            )
            analysis = chat_completion.choices[0].message.content or ""
            return {"success": True, "analysis": analysis, "model": vision_model}

        # Fallback to local Ollama vision endpoint
        from openai import AsyncOpenAI
        base_url = os.getenv("LLM_ENDPOINT", "http://localhost:11434/v1")
        client = AsyncOpenAI(base_url=base_url, api_key="ollama", timeout=20.0)
        vision_model = os.getenv("VISION_MODEL", "llava")

        logger.info(f"Analyzing screen with local endpoint ({base_url}, model: {vision_model})...")
        chat_completion = await client.chat.completions.create(
            model=vision_model,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{b64_image}"
                            }
                        }
                    ]
                }
            ],
            temperature=0.2
        )
        analysis = chat_completion.choices[0].message.content or ""
        return {"success": True, "analysis": analysis, "model": vision_model}

    except Exception as e:
        logger.error(f"Error analyzing screen: {e}")
        return {
            "success": False,
            "error": str(e),
            "fallback_message": "Could not analyze screen. Make sure Groq API key or a local vision model (e.g. llava) is available."
        }


def register_vision_tools(bridge: Any) -> None:
    """Register screen vision analysis tool into MCP bridge."""
    bridge.register_manual_tool(
        name="analyze_screen",
        description="Capture the current computer screen and analyze its visual content, active windows, or error messages",
        input_schema={
            "type": "object",
            "properties": {
                "prompt": {
                    "type": "string",
                    "description": "Specific question or request about the screen (e.g. 'What error is shown in the terminal?')"
                }
            }
        },
        handler=analyze_screen,
        server_name="vision"
    )
