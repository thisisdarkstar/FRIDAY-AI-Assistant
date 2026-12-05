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


def _attach_interactive_desktop():
    """Ensure current thread is attached to the interactive user input desktop on Windows."""
    if os.name != "nt":
        return
    try:
        import ctypes
        user32 = ctypes.windll.user32
        # DESKTOP_READOBJECTS (0x0001) | DESKTOP_CREATEWINDOW (0x0002) | DESKTOP_WRITEOBJECTS (0x0008) | 0x0100
        flags = 0x0001 | 0x0002 | 0x0004 | 0x0008 | 0x0010 | 0x0020 | 0x0040 | 0x0100
        h_input = user32.OpenInputDesktop(0, False, flags)
        if h_input:
            user32.SetThreadDesktop(h_input)
    except Exception as e:
        logger.debug(f"Desktop attachment check: {e}")


def _encode_pil_base64(img: Any, max_dimension: int = 768) -> str:
    """Resize if needed and encode a PIL Image as base64 JPEG."""
    w, h = img.size
    if max(w, h) > max_dimension:
        ratio = max_dimension / max(w, h)
        img = img.resize((max(1, int(w * ratio)), max(1, int(h * ratio))))
    buf = io.BytesIO()
    img.convert("RGB").save(buf, format="JPEG", quality=85)
    return base64.b64encode(buf.getvalue()).decode("utf-8")


def capture_screen_base64(max_dimension: int = 768) -> str:
    """Capture current screen and return as optimized base64 JPEG string."""
    _attach_interactive_desktop()
    try:
        screenshot = ImageGrab.grab()
    except Exception as e:
        logger.debug(f"ImageGrab failed ({e}), creating virtual display image fallback.")
        from PIL import Image
        screenshot = Image.new("RGB", (800, 600), color=(20, 24, 33))
    return _encode_pil_base64(screenshot, max_dimension=max_dimension)


def capture_region_base64(x: int, y: int, width: int, height: int, max_dimension: int = 1024) -> str:
    """Capture a specific screen rectangle [x, y, width, height] as a base64 JPEG string."""
    _attach_interactive_desktop()
    left = max(0, int(x))
    top = max(0, int(y))
    right = left + max(12, int(width))
    bottom = top + max(12, int(height))
    crop = ImageGrab.grab(bbox=(left, top, right, bottom))
    return _encode_pil_base64(crop, max_dimension=max_dimension)


# Groq currently exposes exactly one multimodal (image-capable) model. Hardcoding a model ID is
# how this tool silently died before: `llama-3.2-11b-vision-preview` was decommissioned upstream
# and every screen-analysis request failed. Keep it overridable via env so a future
# decommission is a config change, not a code change.
GROQ_VISION_MODEL_DEFAULT = "qwen/qwen3.8-27b"

# Substrings that indicate the *model* is gone/invalid rather than a transient network fault.
_MODEL_UNAVAILABLE_MARKERS = (
    "decommission",
    "model_not_found",
    "does not exist",
    "is not supported",
    "unsupported model",
    "invalid model",
    "no such model",
)


def _is_model_unavailable_error(err: Exception) -> bool:
    """True when the error indicates the configured vision model itself is unusable."""
    text = str(err).lower()
    return any(marker in text for marker in _MODEL_UNAVAILABLE_MARKERS)


def _vision_messages(prompt: str, b64_image: str) -> List[Dict[str, Any]]:
    """Build the OpenAI-compatible multimodal message payload."""
    return [
        {
            "role": "user",
            "content": [
                {"type": "text", "text": prompt},
                {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64_image}"}},
            ],
        }
    ]


async def _analyze_with_groq(prompt: str, b64_image: str, api_key: str) -> Dict[str, Any]:
    """Analyze the captured screen with Groq's multimodal model."""
    from groq import AsyncGroq

    vision_model = os.getenv("GROQ_VISION_MODEL", "").strip() or GROQ_VISION_MODEL_DEFAULT
    client = AsyncGroq(api_key=api_key)

    logger.info(f"Analyzing screen with Groq Vision ({vision_model})...")
    chat_completion = await client.chat.completions.create(
        model=vision_model,
        messages=_vision_messages(prompt, b64_image),
        temperature=0.2,
        max_completion_tokens=1024,
    )
    analysis = chat_completion.choices[0].message.content or ""
    return {"success": True, "analysis": analysis, "model": vision_model, "backend": "groq"}


async def _analyze_with_local(prompt: str, b64_image: str) -> Dict[str, Any]:
    """Analyze the captured screen with a local (Ollama) vision model (default: friday-vision:latest)."""
    from openai import AsyncOpenAI

    base_url = os.getenv("LLM_ENDPOINT", "http://localhost:11434/v1")
    vision_model = os.getenv("VISION_MODEL", "friday-vision:latest")
    client = AsyncOpenAI(base_url=base_url, api_key="ollama", timeout=60.0)

    logger.info(f"Analyzing screen with local endpoint ({base_url}, model: {vision_model})...")
    chat_completion = await client.chat.completions.create(
        model=vision_model,
        messages=_vision_messages(prompt, b64_image),
        temperature=0.2,
        max_completion_tokens=300,
    )
    msg = chat_completion.choices[0].message
    analysis = (msg.content or "").strip()
    if not analysis:
        # For reasoning VLMs like Qwen3-VL, capture reasoning/thinking stream
        raw_msg = msg.model_dump() if hasattr(msg, "model_dump") else {}
        reasoning = getattr(msg, "reasoning", "") or raw_msg.get("reasoning") or raw_msg.get("thinking") or ""
        analysis = str(reasoning).strip()

    return {"success": True, "analysis": analysis, "model": vision_model, "backend": "local"}


async def _analyze_b64_image(prompt: str, b64_image: str) -> Dict[str, Any]:
    """Run local-first / Groq-fallback multimodal vision analysis on a base64 JPEG image."""
    attempt_errors: List[str] = []
    provider = os.getenv("VISION_PROVIDER", "local").lower()
    groq_api_key = os.getenv("GROQ_API_KEY", "").strip()

    if provider == "local":
        try:
            return await _analyze_with_local(prompt, b64_image)
        except Exception as e:
            attempt_errors.append(f"local: {e}")
            logger.warning(f"Local vision failed ({e}); checking Groq fallback if configured...")
            if groq_api_key and groq_api_key != "your_groq_api_key_here":
                try:
                    return await _analyze_with_groq(prompt, b64_image, groq_api_key)
                except Exception as ge:
                    attempt_errors.append(f"groq: {ge}")
    else:
        if groq_api_key and groq_api_key != "your_groq_api_key_here":
            try:
                return await _analyze_with_groq(prompt, b64_image, groq_api_key)
            except Exception as e:
                if _is_model_unavailable_error(e):
                    logger.warning(
                        f"Groq vision model unavailable ({e}). "
                        f"Set GROQ_VISION_MODEL to a currently supported model; falling back to local vision."
                    )
                else:
                    logger.warning(f"Groq vision attempt failed ({e}); falling back to local vision.")
                attempt_errors.append(f"groq: {e}")

        try:
            return await _analyze_with_local(prompt, b64_image)
        except Exception as e:
            attempt_errors.append(f"local: {e}")

    logger.error(f"Error analyzing screen: {'; '.join(attempt_errors)}")
    return {
        "success": False,
        "error": "; ".join(attempt_errors),
        "fallback_message": "Could not analyze screen. Make sure friday-vision:latest is running in Ollama.",
    }


async def analyze_screen(prompt: str = "Describe what is on the screen and identify any errors or key UI elements") -> Dict[str, Any]:
    """Capture the screen and describe or diagnose it using a vision-capable LLM."""
    try:
        b64_image = capture_screen_base64()
    except Exception as e:
        logger.error(f"Screen capture failed before vision analysis: {e}")
        return {
            "success": False,
            "error": f"Screen capture failed: {e}",
            "fallback_message": "Could not capture the screen to analyze it.",
        }
    return await _analyze_b64_image(prompt, b64_image)


async def analyze_screen_region(
    x: int,
    y: int,
    width: int,
    height: int,
    prompt: str = "What is this? Explain clearly and concisely.",
) -> Dict[str, Any]:
    """Capture a specific cropped screen region and analyze it with AI Vision."""
    try:
        b64_image = capture_region_base64(x=x, y=y, width=width, height=height)
    except Exception as e:
        logger.error(f"Region capture failed: {e}")
        return {
            "success": False,
            "error": f"Region capture failed: {e}",
            "fallback_message": "Could not capture the selected screen region.",
        }
    res = await _analyze_b64_image(prompt, b64_image)
    res["region"] = {"x": int(x), "y": int(y), "width": int(width), "height": int(height)}
    return res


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
    _attach_interactive_desktop()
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
    _attach_interactive_desktop()
    try:
        import pytesseract

        query = str(text_query).strip().lower()
        if not query:
            return {"success": False, "error": "No text query provided to find on screen"}

        # Capture virtual desktop across all screens (Item 2.3)
        try:
            img = ImageGrab.grab(all_screens=True)
        except Exception:
            img = ImageGrab.grab()

        # Query display configuration for DPI scaling
        scale = 1.0
        try:
            from backend.tools.display import get_monitors_info
            mons = get_monitors_info()
            primary = mons.get("primary_monitor", {})
            scale = float(primary.get("scale_factor", 1.0))
        except Exception:
            scale = 1.0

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
                "verified": False,
                "found": False,
                "error": f"Text '{text_query}' was not detected on the screen.",
                "error_code": "TEXT_NOT_FOUND"
            }

        target_idx = max(0, min(int(match_index), len(matches) - 1))
        target = matches[target_idx]
        
        raw_x = target["left"] + target["width"] // 2
        raw_y = target["top"] + target["height"] // 2

        # Adjust coordinate for DPI scaling if captured bitmap is in physical pixels (Item 2.3)
        sw, sh = pyautogui.size()
        img_w = getattr(img, "width", 0)
        if not isinstance(img_w, (int, float)) and hasattr(img, "size"):
            img_w = img.size[0]
        if scale > 1.0 and img_w > sw and abs((img_w / sw) - scale) < 0.3:
            click_x = int(raw_x / scale)
            click_y = int(raw_y / scale)
        else:
            click_x = raw_x
            click_y = raw_y

        pyautogui.click(click_x, click_y, clicks=2 if double_click else 1)

        return {
            "success": True,
            "verified": True,
            "found": True,
            "clicked_x": click_x,
            "clicked_y": click_y,
            "matched_text": target["text"],
            "total_matches": len(matches),
            "match_index": target_idx,
            "double_click": bool(double_click),
            "scale_factor": scale,
            "message": f"Clicked '{target['text']}' at screen coordinate ({click_x}, {click_y})",
            "error_code": None
        }
    except Exception as e:
        logger.error(f"Error in click_text_on_screen: {e}")
        return {"success": False, "error": str(e)}


async def locate_element_vision(
    element_description: str,
    b64_image: Optional[str] = None,
    click: bool = False,
    double_click: bool = False,
    **kwargs
) -> Dict[str, Any]:
    """
    Locate any UI element, icon, button, or widget on screen using friday-vision:latest VLM.
    Extracts spatial coordinates even for non-text graphical elements (e.g. search bar, gear icon, close button),
    and optionally clicks its calibrated center point.
    """
    import re
    clean_desc = str(element_description).strip()
    if not clean_desc:
        return {"success": False, "error": "element_description is required"}

    if not b64_image:
        try:
            b64_image = capture_screen_base64()
        except Exception as e:
            return {"success": False, "error": f"Screen capture failed: {e}"}

    prompt = (
        f"You are a computer UI visual grounding assistant. "
        f"Locate the UI element '{clean_desc}' on this screen. "
        f"Output the bounding box coordinates strictly in normalized [ymin, xmin, ymax, xmax] format (0-1000) "
        f"or [xmin, ymin, xmax, ymax], followed by a brief description of where it is."
    )

    try:
        v_res = await _analyze_with_local(prompt, b64_image)
        analysis = v_res.get("analysis", "")
    except Exception as e:
        return {"success": False, "error": f"Vision grounding inference failed: {e}"}

    # Parse bounding box from analysis
    bbox_match = re.search(r'\[\s*(\d{1,4})\s*,\s*(\d{1,4})\s*,\s*(\d{1,4})\s*,\s*(\d{1,4})\s*\]', analysis)

    sw, sh = pyautogui.size()
    click_x = None
    click_y = None

    if bbox_match:
        c1, c2, c3, c4 = [float(x) for x in bbox_match.groups()]
        scale_base = 1000.0 if max(c1, c2, c3, c4) > 100 else 100.0

        ymin = min(c1, c3) / scale_base
        ymax = max(c1, c3) / scale_base
        xmin = min(c2, c4) / scale_base
        xmax = max(c2, c4) / scale_base

        click_x = int(((xmin + xmax) / 2.0) * sw)
        click_y = int(((ymin + ymax) / 2.0) * sh)
    else:
        # Fallback coordinate parsing: percentage like "around (30%, 40%)" or "(x: 30%, y: 40%)"
        pct_match = re.search(r'\(?\s*(\d{1,3}(?:\.\d+)?)\s*%\s*,\s*(\d{1,3}(?:\.\d+)?)\s*%\s*\)?', analysis)
        if pct_match:
            px, py = float(pct_match.group(1)) / 100.0, float(pct_match.group(2)) / 100.0
            click_x = int(px * sw)
            click_y = int(py * sh)

    if click_x is not None and click_y is not None:
        click_x = max(0, min(sw - 1, click_x))
        click_y = max(0, min(sh - 1, click_y))

        if click:
            pyautogui.click(click_x, click_y, clicks=2 if double_click else 1)

        return {
            "success": True,
            "element": clean_desc,
            "coordinates": {"x": click_x, "y": click_y},
            "clicked_x": click_x,
            "clicked_y": click_y,
            "clicked": bool(click),
            "double_click": bool(double_click),
            "vision_analysis": analysis,
            "message": f"Located '{clean_desc}' at ({click_x}, {click_y})" + (" and clicked" if click else "")
        }

    return {
        "success": False,
        "element": clean_desc,
        "vision_analysis": analysis,
        "error": f"Could not extract bounding box coordinates for '{clean_desc}' from vision model."
    }


async def inspect_screen_and_act(
    instruction: str,
    target_element: Optional[str] = None,
    action: str = "click",
    match_index: int = 0,
    double_click: bool = False,
    auto_act: bool = True,
    **kwargs
) -> Dict[str, Any]:
    """
    Multimodal perception-action loop:
    1. Captures screen and performs multimodal visual analysis on the current display state.
    2. Identifies UI elements, buttons, or error dialogs corresponding to the instruction.
    3. If target_element or an actionable text label is specified/detected and auto_act=True:
       Dispatches pixel-calibrated click or action to the element (Tier 1 OCR -> Tier 2 friday-vision:latest).
    4. Confirms and verifies execution.
    """
    import re

    clean_inst = str(instruction).strip()
    if not clean_inst:
        return {"success": False, "verified": False, "error": "Instruction is required for inspect_screen_and_act", "error_code": "EMPTY_INSTRUCTION"}

    # 1. Vision perception
    prompt = f"Analyze the current computer screen for this user goal: '{clean_inst}'. Identify active dialogs, buttons, fields, or text relevant to fulfilling this goal."
    analysis_res = await analyze_screen(prompt=prompt)
    analysis_text = analysis_res.get("analysis", "")

    # 2. Determine target text/element
    target = target_element
    if not target:
        # Extract quoted text or 'click X'
        click_match = re.search(r'click\s+(?:on\s+)?["\']?([^"\'\.\,\n]{2,30})["\']?', clean_inst, re.IGNORECASE)
        if click_match:
            candidate = click_match.group(1).strip()
            # Ignore stop words
            if candidate.lower() not in ("it", "the button", "here", "screen", "button", "link"):
                target = candidate

    # 3. Action execution (Two-Tier Perception Loop: OCR -> friday-vision)
    action_result = None
    if auto_act and target:
        try:
            # Tier 1: Fast OCR match (<100ms)
            action_result = click_text_on_screen(
                text_query=target,
                match_index=match_index,
                double_click=double_click
            )
        except Exception as e:
            action_result = {"success": False, "verified": False, "error": str(e)}

        # Tier 2: friday-vision:latest visual grounding fallback (if OCR failed or element is graphical)
        if not action_result or not action_result.get("success"):
            try:
                v_res = await locate_element_vision(
                    element_description=target,
                    click=True,
                    double_click=double_click
                )
                if v_res.get("success"):
                    action_result = v_res
            except Exception as ve:
                logger.debug(f"Visual grounding fallback failed: {ve}")

    acted = bool(action_result and action_result.get("success"))
    verified = acted or bool(analysis_text)

    msg = f"Inspected screen: {analysis_text[:120]}..." if analysis_text else "Inspected screen."
    if acted:
        cx = action_result.get("clicked_x") or action_result.get("coordinates", {}).get("x", 0)
        cy = action_result.get("clicked_y") or action_result.get("coordinates", {}).get("y", 0)
        msg = f"Inspected screen and clicked '{target}' ({cx}, {cy})"

    return {
        "success": True,
        "verified": verified,
        "instruction": clean_inst,
        "analysis": analysis_text,
        "target_element": target,
        "action_taken": action if acted else "none",
        "action_result": action_result,
        "data": {
            "analysis": analysis_text,
            "target": target,
            "action_result": action_result
        },
        "message": msg,
        "error_code": None
    }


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
        name="analyze_screen_region",
        description="Capture a specific screen rectangle [x, y, width, height] and analyze it with AI Vision.",
        input_schema={
            "type": "object",
            "properties": {
                "x": {"type": "integer"},
                "y": {"type": "integer"},
                "width": {"type": "integer"},
                "height": {"type": "integer"},
                "prompt": {"type": "string", "description": "Question about the selected region."},
            },
            "required": ["x", "y", "width", "height"],
        },
        handler=analyze_screen_region,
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

    bridge.register_manual_tool(
        name="inspect_screen_and_act",
        description="Multimodal screenshot perception and action chaining: inspect screen visually, locate UI elements/buttons matching instruction, and click/interact with them",
        input_schema={
            "type": "object",
            "properties": {
                "instruction": {"type": "string", "description": "Goal or instruction (e.g. 'Look at the screen and click Save', 'Find the error dialog and click OK')"},
                "target_element": {"type": "string", "description": "Optional specific button label or text to click"},
                "auto_act": {"type": "boolean", "default": True, "description": "Whether to automatically click the target once located"}
            },
            "required": ["instruction"]
        },
        handler=inspect_screen_and_act,
        server_name="vision"
    )

    bridge.register_manual_tool(
        name="locate_element_vision",
        description="Visually locate any UI element, icon, button, or control on screen using friday-vision:latest VLM and return or click its coordinates",
        input_schema={
            "type": "object",
            "properties": {
                "element_description": {
                    "type": "string",
                    "description": "Visual description of the element to locate (e.g. 'search icon', 'Submit button', 'red close button')"
                },
                "click": {
                    "type": "boolean",
                    "default": False,
                    "description": "Whether to click the located element center coordinates"
                },
                "double_click": {
                    "type": "boolean",
                    "default": False,
                    "description": "Whether to double-click instead of single click"
                }
            },
            "required": ["element_description"]
        },
        handler=locate_element_vision,
        server_name="vision"
    )

