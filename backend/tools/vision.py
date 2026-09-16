"""
FRIDAY Screen Vision & Multimodal Understanding Tool
Captures the current desktop screen or active window and analyzes it with vision LLMs.
"""

import base64
import io
import logging
import os
import time
from typing import Any, Dict, List, Optional
from PIL import ImageGrab
import pyautogui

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
            try:
                from groq import AsyncGroq
                client = AsyncGroq(api_key=groq_api_key)
                vision_model = os.getenv("GROQ_VISION_MODEL", "llama-3.2-90b-vision-preview")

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
            except Exception as groq_err:
                logger.warning(f"Groq vision analysis failed ({groq_err}), falling back to alternative vision provider...")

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


def extract_text_ocr(bbox: Optional[list] = None) -> Dict[str, Any]:
    """
    Extract visible on-screen text using Optical Character Recognition (OCR).
    Optional bbox: [left, top, right, bottom] in screen coordinates.
    """
    try:
        import pytesseract

        if bbox and len(bbox) == 4:
            img = ImageGrab.grab(bbox=tuple(bbox))
        else:
            img = ImageGrab.grab()

        text = pytesseract.image_to_string(img).strip()
        return {
            "success": True,
            "text": text,
            "character_count": len(text),
            "bbox": bbox
        }
    except Exception as e:
        logger.error(f"OCR extraction error: {e}")
        return {"success": False, "error": str(e)}


def capture_window_screenshot(window_title: Optional[str] = None, save_path: Optional[str] = None, **kwargs) -> Dict[str, Any]:
    """Capture a screenshot of a specific application window or the active screen."""
    try:
        import pygetwindow as gw
        target_title = window_title or kwargs.get("title", kwargs.get("window", ""))
        
        if target_title:
            clean_kw = target_title.lower().strip()
            matching = [w for w in gw.getAllWindows() if clean_kw in w.title.lower() and w.visible]
            win = matching[0] if matching else None
        else:
            win = gw.getActiveWindow()

        if win:
            if win.isMinimized:
                win.restore()
            bbox = (win.left, win.top, win.right, win.bottom)
            img = ImageGrab.grab(bbox=bbox)
            win_name = win.title
        else:
            img = ImageGrab.grab()
            win_name = "Full Screen"

        if not save_path:
            os.makedirs("data/screenshots", exist_ok=True)
            save_path = f"data/screenshots/window_{int(time.time())}.png"

        img.save(save_path)
        return {
            "success": True,
            "window_title": win_name,
            "path": save_path,
            "message": f"Captured '{win_name}' to '{save_path}'"
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def click_text_on_screen(
    text_query: str,
    match_index: int = 0,
    double_click: bool = False,
    **kwargs
) -> Dict[str, Any]:
    """
    Find text displayed on the screen using OCR and automatically click or double-click its center coordinates.
    Ideal for clicking buttons, links, or text labels that lack direct UI automation identifiers.
    """
    try:
        import pytesseract

        query = str(text_query).strip().lower()
        if not query:
            return {"success": False, "error": "No text query provided to find on screen"}

        # Capture entire screen
        img = ImageGrab.grab()
        # Extract data dictionary from OCR
        data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)
        
        n_boxes = len(data.get("text", []))
        matches = []
        
        # 1. First pass: exact or substring match in individual words
        for i in range(n_boxes):
            word = str(data["text"][i]).strip()
            conf_val = data["conf"][i]
            conf = int(conf_val) if str(conf_val).lstrip('-').isdigit() and int(conf_val) != -1 else 0
            if conf > 20 and word:
                if query in word.lower():
                    matches.append({
                        "text": word,
                        "left": int(data["left"][i]),
                        "top": int(data["top"][i]),
                        "width": int(data["width"][i]),
                        "height": int(data["height"][i]),
                        "confidence": conf
                    })

        # 2. Multi-word phrase search if query has multiple words and single-word pass didn't match
        if not matches and " " in query:
            lines = {}
            for i in range(n_boxes):
                word = str(data["text"][i]).strip()
                line_id = (data["block_num"][i], data["par_num"][i], data["line_num"][i])
                if line_id not in lines:
                    lines[line_id] = []
                if word:
                    lines[line_id].append({
                        "text": word,
                        "left": int(data["left"][i]),
                        "top": int(data["top"][i]),
                        "width": int(data["width"][i]),
                        "height": int(data["height"][i])
                    })
            
            for line_id, word_list in lines.items():
                line_str = " ".join(w["text"] for w in word_list).lower()
                if query in line_str:
                    left = min(w["left"] for w in word_list)
                    top = min(w["top"] for w in word_list)
                    right = max(w["left"] + w["width"] for w in word_list)
                    bottom = max(w["top"] + w["height"] for w in word_list)
                    matches.append({
                        "text": " ".join(w["text"] for w in word_list),
                        "left": left,
                        "top": top,
                        "width": right - left,
                        "height": bottom - top,
                        "confidence": 75
                    })

        if not matches:
            return {
                "success": False,
                "found": False,
                "error": f"Text '{text_query}' was not detected on the screen."
            }

        target_idx = max(0, min(int(match_index), len(matches) - 1))
        target = matches[target_idx]
        
        click_x = target["left"] + target["width"] // 2
        click_y = target["top"] + target["height"] // 2

        pyautogui.click(click_x, click_y, clicks=2 if double_click else 1)

        return {
            "success": True,
            "found": True,
            "clicked_x": click_x,
            "clicked_y": click_y,
            "matched_text": target["text"],
            "total_matches": len(matches),
            "match_index": target_idx,
            "double_click": bool(double_click),
            "message": f"Clicked '{target['text']}' at screen coordinate ({click_x}, {click_y})"
        }
    except Exception as e:
        logger.error(f"Error in click_text_on_screen: {e}")
        return {"success": False, "error": str(e)}


def register_vision_tools(bridge: Any) -> None:
    """Register screen vision analysis and OCR tools into MCP bridge."""
    bridge.register_manual_tool(
        name="analyze_screen",
        description="Capture the current computer screen and analyze its visual content, active windows, or error messages with AI Vision",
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

    bridge.register_manual_tool(
        name="extract_text_ocr",
        description="Extract raw text from the current screen or a bounding box using local OCR",
        input_schema={
            "type": "object",
            "properties": {
                "bbox": {
                    "type": "array",
                    "items": {"type": "integer"},
                    "description": "Optional bounding box [left, top, right, bottom]"
                }
            }
        },
        handler=extract_text_ocr,
        server_name="vision"
    )

    bridge.register_manual_tool(
        name="click_text_on_screen",
        description="Locate text/labels on the screen using OCR and automatically click or double-click its center coordinate",
        input_schema={
            "type": "object",
            "properties": {
                "text_query": {
                    "type": "string",
                    "description": "Text, button label, or title to visually locate and click"
                },
                "match_index": {
                    "type": "integer",
                    "default": 0,
                    "description": "Index of occurrence to click if text appears multiple times (0-based)"
                },
                "double_click": {
                    "type": "boolean",
                    "default": False,
                    "description": "Whether to double-click instead of single click"
                }
            },
            "required": ["text_query"]
        },
        handler=click_text_on_screen,
        server_name="vision"
    )

    bridge.register_manual_tool(
        name="capture_window_screenshot",
        description="Capture a screenshot of a specific window by title keyword",
        input_schema={
            "type": "object",
            "properties": {
                "window_title": {"type": "string", "description": "Title keyword of the window"},
                "save_path": {"type": "string", "description": "Optional save path"}
            },
            "required": ["window_title"]
        },
        handler=capture_window_screenshot,
        server_name="vision"
    )
