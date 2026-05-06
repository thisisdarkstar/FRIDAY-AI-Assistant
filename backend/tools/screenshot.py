"""
Screenshot Tools - Capture screen or regions
"""

import base64
import hashlib
import io
import os
import logging
import time
from typing import Optional
from datetime import datetime

logger = logging.getLogger(__name__)

SCREENSHOT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "screenshots")

# ---------------------------------------------------------------------------
# Vision cache: avoids re-calling the LLM for the same screenshot + question
# within a short window.  Keyed by (image_sha256, question_lower).
# ---------------------------------------------------------------------------
_VISION_CACHE: dict[tuple[str, str], tuple[float, dict]] = {}
_VISION_CACHE_TTL = 10.0  # seconds


def _image_to_base64(image) -> str:
    """Encode a PIL Image as a PNG base64 string."""
    buf = io.BytesIO()
    image.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("utf-8")


def _image_sha256(image) -> str:
    """Quick content fingerprint for cache keying."""
    buf = io.BytesIO()
    image.save(buf, format="PNG")
    return hashlib.sha256(buf.getvalue()).hexdigest()[:16]


def _call_vision_llm(
    b64_image: str,
    prompt: str,
    timeout: float = 60.0,
) -> str:
    """
    Call the configured LLM with a vision prompt.
    Uses the OpenAI-compatible client already set up for FRIDAY.
    Raises on network/auth error so the caller can surface a clear message.
    """
    from backend.core.llm import get_llm_client
    import os

    client = get_llm_client()
    model = os.getenv("VISION_MODEL") or os.getenv("LLM_MODEL") or os.getenv("MODEL_NAME", "gpt-4o")

    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/png;base64,{b64_image}"},
                    },
                    {"type": "text", "text": prompt},
                ],
            }
        ],
        max_tokens=512,
        timeout=timeout,
    )
    return (response.choices[0].message.content or "").strip()


def _get_screenshot_path(filename: str = None) -> str:
    """Get screenshot save path."""
    os.makedirs(SCREENSHOT_DIR, exist_ok=True)
    if filename is None:
        filename = f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    return os.path.join(SCREENSHOT_DIR, filename)


def _list_screenshot_filenames() -> list[str]:
    os.makedirs(SCREENSHOT_DIR, exist_ok=True)
    files = [f for f in os.listdir(SCREENSHOT_DIR) if f.endswith(".png")]
    files.sort(reverse=True)
    return files


def _filename_for_index(index: int) -> Optional[str]:
    files = _list_screenshot_filenames()
    if 1 <= index <= len(files):
        return files[index - 1]
    return None


def take_screenshot(save_path: str = None) -> dict:
    """Take full screen screenshot."""
    try:
        from PIL import ImageGrab
        import numpy as np
        
        if save_path is None:
            save_path = _get_screenshot_path()
        
        screenshot = ImageGrab.grab()
        screenshot.save(save_path)
        
        logger.info("Screenshot saved: %s", save_path)
        return {"success": True, "path": save_path}
    except Exception as e:
        logger.exception("Screenshot error")
        return {"success": False, "error": str(e)}


def open_screenshot(filename: str = None) -> dict:
    """Open a screenshot file in default viewer."""
    try:
        files = _list_screenshot_filenames()
        
        if not files:
            return {"success": False, "error": "No screenshots found"}
        
        # Use specified filename or latest
        if filename:
            if filename in files:
                filepath = os.path.join(SCREENSHOT_DIR, filename)
            else:
                return {"success": False, "error": f"Screenshot '{filename}' not found"}
        else:
            filepath = os.path.join(SCREENSHOT_DIR, files[0])
        
        os.startfile(filepath)
        logger.info("Opened screenshot: %s", filepath)
        return {"success": True, "path": filepath}
    except Exception as e:
        logger.exception("Open screenshot error")
        return {"success": False, "error": str(e)}


def open_screenshot_index(index: int) -> dict:
    """Open a screenshot by one-based recency index."""
    try:
        filename = _filename_for_index(int(index))
        if not filename:
            return {"success": False, "error": "Screenshot not found"}
        return open_screenshot(filename)
    except Exception as e:
        logger.exception("Open screenshot by index error")
        return {"success": False, "error": str(e)}


def take_region_screenshot(x: int, y: int, width: int, height: int, save_path: str = None) -> dict:
    """Take screenshot of specific region."""
    try:
        from PIL import ImageGrab
        
        if save_path is None:
            save_path = _get_screenshot_path()
        
        screenshot = ImageGrab.grab(bbox=(x, y, x + width, y + height))
        screenshot.save(save_path)
        
        logger.info("Region screenshot saved: %s", save_path)
        return {"success": True, "path": save_path, "region": {"x": x, "y": y, "width": width, "height": height}}
    except Exception as e:
        logger.exception("Region screenshot error")
        return {"success": False, "error": str(e)}


def describe_screen(
    x: int = None,
    y: int = None,
    width: int = None,
    height: int = None,
) -> dict:
    """Capture the screen or a region and return quick OCR-based context."""
    try:
        from PIL import ImageGrab

        coords = (x, y, width, height)
        region = None
        bbox = None
        if any(value is not None for value in coords):
            if any(value is None for value in coords):
                return {"success": False, "error": "Screen region needs x, y, width, and height"}
            x_i, y_i, width_i, height_i = (int(x), int(y), int(width), int(height))
            if width_i <= 0 or height_i <= 0:
                return {"success": False, "error": "Screen region width and height must be positive"}
            bbox = (x_i, y_i, x_i + width_i, y_i + height_i)
            region = {"x": x_i, "y": y_i, "width": width_i, "height": height_i}

        image = ImageGrab.grab(bbox=bbox)
        image_width = getattr(image, "width", None) or getattr(image, "size", (0, 0))[0]
        image_height = getattr(image, "height", None) or getattr(image, "size", (0, 0))[1]

        ocr_text = ""
        ocr_error = ""
        try:
            import pytesseract
            from backend.tools.automation import _configure_tesseract_binary

            _configure_tesseract_binary(pytesseract)
            ocr_text = (pytesseract.image_to_string(image) or "").strip()
        except Exception as exc:
            ocr_error = str(exc)

        snippet = " ".join(ocr_text.split())[:240]
        if snippet:
            message = f"Screen captured ({image_width} by {image_height}). Visible text: {snippet}"
        elif ocr_error:
            message = f"Screen captured ({image_width} by {image_height}), but OCR is unavailable."
        else:
            message = f"Screen captured ({image_width} by {image_height}). I couldn't read any visible text."

        return {
            "success": True,
            "message": message,
            "width": image_width,
            "height": image_height,
            "region": region,
            "text": ocr_text,
            "ocr_available": not bool(ocr_error),
            "ocr_error": ocr_error,
        }
    except Exception as e:
        logger.exception("Describe screen error")
        return {"success": False, "error": str(e)}


def list_screenshots() -> dict:
    """List all saved screenshots with details."""
    try:
        files = _list_screenshot_filenames()
        
        file_details = []
        for i, f in enumerate(files):
            filepath = os.path.join(SCREENSHOT_DIR, f)
            try:
                stat = os.stat(filepath)
                file_details.append({
                    "index": i + 1,
                    "name": f,
                    "path": filepath,
                    "size": stat.st_size,
                    "created": stat.st_ctime,
                    "modified": stat.st_mtime,
                })
            except:
                file_details.append({
                    "index": i + 1,
                    "name": f,
                    "path": filepath,
                })
        
        return {"success": True, "files": file_details, "count": len(files), "dir": SCREENSHOT_DIR}
    except Exception as e:
        logger.exception("List screenshots error")
        return {"success": False, "error": str(e)}


def delete_screenshot(filename: str = None) -> dict:
    """Delete a specific screenshot by filename or the most recent one."""
    try:
        files = _list_screenshot_filenames()
        
        if not files:
            return {"success": False, "error": "No screenshots to delete"}
        
        # If no filename provided, delete the most recent one
        if filename is None:
            filename = files[0]
        
        # Check if file exists
        if filename not in files:
            return {"success": False, "error": f"Screenshot '{filename}' not found"}
        
        filepath = os.path.join(SCREENSHOT_DIR, filename)
        os.remove(filepath)
        logger.info("Deleted screenshot: %s", filename)
        return {"success": True, "deleted": filename, "message": "Screenshot deleted."}
    except Exception as e:
        logger.exception("Delete screenshot error")
        return {"success": False, "error": str(e)}


def delete_screenshot_index(index: int) -> dict:
    """Delete a screenshot by one-based recency index."""
    try:
        filename = _filename_for_index(int(index))
        if not filename:
            return {"success": False, "error": "Screenshot not found"}
        return delete_screenshot(filename)
    except Exception as e:
        logger.exception("Delete screenshot by index error")
        return {"success": False, "error": str(e)}


def delete_all_screenshots() -> dict:
    """Delete all screenshots in the screenshot directory."""
    try:
        os.makedirs(SCREENSHOT_DIR, exist_ok=True)
        files = [f for f in os.listdir(SCREENSHOT_DIR) if f.endswith('.png')]
        
        if not files:
            return {"success": False, "error": "No screenshots to delete"}
        
        deleted_count = 0
        for f in files:
            try:
                filepath = os.path.join(SCREENSHOT_DIR, f)
                os.remove(filepath)
                deleted_count += 1
            except Exception as e:
                logger.warning("Failed to delete screenshot %s: %s", f, e, exc_info=True)
        
        logger.info("Deleted %d screenshots", deleted_count)
        return {
            "success": True,
            "deleted": deleted_count,
            "message": f"Deleted {deleted_count} screenshot(s).",
        }
    except Exception as e:
        logger.exception("Delete all screenshots error")
        return {"success": False, "error": str(e)}


def take_picture() -> dict:
    """Open Windows Camera app for taking a picture/selfie."""
    try:
        import subprocess
        if os.name == 'nt':  # Windows
            # Try multiple methods to open camera
            methods = [
                ["cmd", "/c", "start", "", "ms-camera:"],
            ]
            for method in methods:
                try:
                    subprocess.Popen(method, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    return {"success": True, "message": "Camera opened"}
                except:
                    continue
            # Fallback - try shell execute
            try:
                os.startfile("ms-camera:")
                return {"success": True, "message": "Camera opened"}
            except:
                pass
            return {"success": True, "message": "Attempted to open camera"}
        else:
            return {"success": False, "error": "Camera only works on Windows"}
    except Exception as e:
        logger.exception("Camera error")
        return {"success": False, "error": str(e)}


def describe_screen_with_vision(
    x: int = None,
    y: int = None,
    width: int = None,
    height: int = None,
    question: str = None,
) -> dict:
    """
    Capture the screen (or a region) and ask the vision LLM to describe it.

    If `question` is given, the LLM answers that specific question about the
    screen.  Otherwise it returns a structured description covering the active
    app, visible elements, and readable text.

    Results are cached for 10 s on (image_hash, question) to serve follow-up
    queries cheaply.
    """
    try:
        from PIL import ImageGrab

        bbox = None
        region = None
        if any(v is not None for v in (x, y, width, height)):
            if any(v is None for v in (x, y, width, height)):
                return {"success": False, "error": "Region needs x, y, width, and height"}
            x_i, y_i, w_i, h_i = int(x), int(y), int(width), int(height)
            if w_i <= 0 or h_i <= 0:
                return {"success": False, "error": "Region width and height must be positive"}
            bbox = (x_i, y_i, x_i + w_i, y_i + h_i)
            region = {"x": x_i, "y": y_i, "width": w_i, "height": h_i}

        image = ImageGrab.grab(bbox=bbox)
        img_hash = _image_sha256(image)
        cache_key = (img_hash, (question or "").lower().strip())

        now = time.monotonic()
        cached = _VISION_CACHE.get(cache_key)
        if cached is not None:
            ts, payload = cached
            if now - ts < _VISION_CACHE_TTL:
                logger.debug("[vision] cache hit key=%s", cache_key)
                return {**payload, "cached": True}

        b64 = _image_to_base64(image)

        if question:
            prompt = (
                f"Answer this question about the screenshot: {question}\n"
                "Be concise and factual. If the answer is not visible, say so."
            )
        else:
            prompt = (
                "Describe this screenshot in a structured way. Include:\n"
                "1. Active application or window name\n"
                "2. Key UI elements visible (buttons, menus, text fields, etc.)\n"
                "3. Any important text content visible\n"
                "4. Overall context of what the user is doing\n"
                "Keep the description under 150 words."
            )

        description = _call_vision_llm(b64, prompt)

        payload = {
            "success": True,
            "description": description,
            "region": region,
            "cached": False,
        }
        _VISION_CACHE[cache_key] = (now, payload)
        return payload

    except Exception as exc:
        logger.warning("describe_screen_with_vision failed: %s", exc)
        return {"success": False, "error": str(exc)}


def find_element_with_vision(description: str) -> dict:
    """
    Take a screenshot and ask the vision LLM to locate a UI element matching
    `description`.  Returns coordinates if confidence >= 0.5.

    If confidence is 0.5–0.7 the result includes `preview=True` so the caller
    can ask the user to confirm before clicking.
    """
    if not (description or "").strip():
        return {"success": False, "error": "No element description provided"}

    try:
        import pyautogui
        from PIL import ImageGrab

        image = ImageGrab.grab()
        screen_width, screen_height = pyautogui.size()
        b64 = _image_to_base64(image)

        prompt = (
            f"Find the UI element that matches this description: '{description}'\n\n"
            f"The screen resolution is {screen_width}x{screen_height} pixels.\n"
            "Respond with ONLY valid JSON in this exact format:\n"
            '{"found": true/false, "x": <int>, "y": <int>, '
            '"confidence": <0.0-1.0>, "label": "<visible text or icon name>", '
            '"reasoning": "<one sentence>"}\n'
            "If not found, set found=false and x=0, y=0, confidence=0."
        )

        raw = _call_vision_llm(b64, prompt)

        import json
        import re

        json_match = re.search(r"\{[^{}]+\}", raw, re.DOTALL)
        if not json_match:
            return {"success": False, "error": f"Vision model returned non-JSON: {raw[:120]}"}

        data = json.loads(json_match.group())
        found = bool(data.get("found"))
        confidence = float(data.get("confidence", 0))
        x_coord = int(data.get("x", 0))
        y_coord = int(data.get("y", 0))
        label = str(data.get("label", ""))
        reasoning = str(data.get("reasoning", ""))

        if not found or confidence < 0.5:
            return {
                "success": False,
                "found": False,
                "confidence": confidence,
                "description": description,
                "error": f"Element '{description}' not found on screen",
            }

        # Clamp to screen bounds
        x_coord = max(0, min(screen_width - 1, x_coord))
        y_coord = max(0, min(screen_height - 1, y_coord))

        result = {
            "success": True,
            "found": True,
            "x": x_coord,
            "y": y_coord,
            "confidence": confidence,
            "label": label,
            "reasoning": reasoning,
            "description": description,
            "screen_width": screen_width,
            "screen_height": screen_height,
        }

        # Low confidence → return preview, don't click yet
        if confidence < 0.7:
            result["preview"] = True
            result["message"] = (
                f"I found what looks like '{label}' at ({x_coord}, {y_coord}) "
                f"with {int(confidence * 100)}% confidence. Say 'yes' to click it."
            )
        else:
            result["preview"] = False

        return result

    except Exception as exc:
        logger.warning("find_element_with_vision failed: %s", exc)
        return {"success": False, "error": str(exc)}


def take_and_open_screenshot() -> dict:
    """Take a screenshot and immediately open it."""
    take_res = take_screenshot()
    if not take_res.get("success"):
        return take_res
    
    # Open the newly taken screenshot
    path = take_res.get("path")
    if path and os.path.exists(path):
        try:
            os.startfile(path)
            return {"success": True, "path": path, "message": "Screenshot taken and opened."}
        except Exception as e:
            return {"success": True, "path": path, "message": f"Screenshot taken but could not open: {e}"}
    return take_res
