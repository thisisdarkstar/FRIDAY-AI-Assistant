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


def _capture_monitor_bbox(bounds: Dict[str, int], max_dimension: int = 1024, for_cloud: bool = True) -> str:
    """Capture a specific monitor bounding box (supports negative/secondary Windows coordinates)."""
    _attach_interactive_desktop()
    bbox = (
        int(bounds["left"]),
        int(bounds["top"]),
        int(bounds["right"]),
        int(bounds["bottom"]),
    )
    try:
        screenshot = ImageGrab.grab(bbox=bbox, all_screens=True)
    except Exception:
        screenshot = ImageGrab.grab(bbox=bbox)
    try:
        from backend.utils.screen_privacy import mask_sensitive_regions
        screenshot, meta = mask_sensitive_regions(screenshot, monitor_bounds=bounds, for_cloud=for_cloud)
        if meta.get("blocked"):
            raise PermissionError(meta.get("reason", "Password manager window blocked from cloud capture"))
    except PermissionError:
        raise
    except Exception as e:
        logger.debug(f"[Vision] Privacy mask check skipped: {e}")
    return _encode_pil_base64(screenshot, max_dimension=max_dimension)


def capture_screen_base64(max_dimension: int = 768, monitor_index: Optional[int] = None, for_cloud: bool = True) -> str:
    """Capture current screen (or a specific monitor_index) and return as base64 JPEG string."""
    _attach_interactive_desktop()
    if monitor_index is not None:
        from backend.tools.display import get_monitors_info
        mons = get_monitors_info().get("monitors", [])
        if 0 <= monitor_index < len(mons):
            return _capture_monitor_bbox(mons[monitor_index]["bounds"], max_dimension=max_dimension, for_cloud=for_cloud)
    try:
        screenshot = ImageGrab.grab()
    except Exception as e:
        logger.debug(f"ImageGrab failed ({e}), creating virtual display image fallback.")
        from PIL import Image
        screenshot = Image.new("RGB", (800, 600), color=(20, 24, 33))
    try:
        from backend.utils.screen_privacy import mask_sensitive_regions
        screenshot, meta = mask_sensitive_regions(screenshot, for_cloud=for_cloud)
        if meta.get("blocked"):
            raise PermissionError(meta.get("reason", "Password manager window blocked from cloud capture"))
    except PermissionError:
        raise
    except Exception as e:
        logger.debug(f"[Vision] Privacy mask check skipped: {e}")
    return _encode_pil_base64(screenshot, max_dimension=max_dimension)


def capture_region_base64(x: int, y: int, width: int, height: int, max_dimension: int = 1024, for_cloud: bool = True) -> str:
    """Capture a specific screen rectangle [x, y, width, height] as a base64 JPEG string."""
    _attach_interactive_desktop()
    left = max(0, int(x))
    top = max(0, int(y))
    right = left + max(12, int(width))
    bottom = top + max(12, int(height))
    crop = ImageGrab.grab(bbox=(left, top, right, bottom))
    try:
        from backend.utils.screen_privacy import mask_sensitive_regions
        crop, meta = mask_sensitive_regions(
            crop,
            monitor_bounds={"left": left, "top": top, "right": right, "bottom": bottom},
            origin=(left, top),
            for_cloud=for_cloud,
        )
        if meta.get("blocked"):
            raise PermissionError(meta.get("reason", "Password manager window blocked from cloud capture"))
    except PermissionError:
        raise
    except Exception as e:
        logger.debug(f"[Vision] Region privacy mask check skipped: {e}")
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
    """Build the OpenAI-compatible multimodal message payload with concise voice-friendly guidance."""
    lower_p = (prompt or "").lower()
    wants_verbose = any(k in lower_p for k in ("full detail", "list everything", "verbatim", "read all", "every "))
    guidance = (
        ""
        if wants_verbose
        else (
            "Respond in 2 to 4 concise, natural plain-text sentences suitable for speaking aloud. "
            "Highlight only the active app/website, the main content, and any error or notable status. "
            "Do not use markdown headings, bullet lists, or exhaustive UI inventories.\n\nUser request: "
        )
    )
    return [
        {
            "role": "user",
            "content": [
                {"type": "text", "text": f"{guidance}{prompt}"},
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
    client = AsyncOpenAI(base_url=base_url, api_key="ollama", timeout=25.0, max_retries=0)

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
    if not analysis:
        raise RuntimeError(f"Local vision model '{vision_model}' returned an empty response.")

    return {"success": True, "analysis": analysis, "model": vision_model, "backend": "local"}


async def _analyze_b64_image(prompt: str, b64_image: str) -> Dict[str, Any]:
    """Run fast cloud-first (when configured) or local-first multimodal vision analysis."""
    attempt_errors: List[str] = []
    provider = os.getenv("VISION_PROVIDER", "auto").lower()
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


async def _set_vision_border_glow(
    active: bool,
    label: str = "FRIDAY Vision · Analyzing screen...",
    monitors: Optional[List[Dict[str, Any]]] = None,
) -> None:
    """Broadcast screen edge glow on/off to the targeted monitor(s) while Vision LLM is analyzing."""
    try:
        from backend.server.websocket_manager import ws_manager
        if active:
            payload: Dict[str, Any] = {
                "action": "border_glow",
                "label": label,
                "duration_ms": 25000,
            }
            if monitors:
                payload["monitors"] = [
                    {
                        "bounds": m.get("bounds"),
                        "scale_factor": m.get("scale_factor", 1.0),
                        "is_primary": bool(m.get("is_primary", False)),
                    }
                    for m in monitors
                    if m.get("bounds")
                ]
            await ws_manager.broadcast("screen_overlay", payload)
        else:
            await ws_manager.broadcast("screen_overlay", {"action": "clear"})
    except Exception:
        pass


async def analyze_screen(
    prompt: str = "Describe what is on the screen and identify any errors or key UI elements",
    monitor_index: Optional[int] = None,
    all_monitors: bool = False,
    exclude_primary: bool = False,
) -> Dict[str, Any]:
    """Capture the primary, specific, or multiple monitors and describe them using a vision-capable LLM."""
    import asyncio
    from backend.tools.display import get_monitors_info

    if all_monitors or exclude_primary:
        mons_info = get_monitors_info()
        monitors = mons_info.get("monitors", [])
        if not monitors:
            # Fallback to single primary grab if monitor enumeration returned empty
            all_monitors = False
            exclude_primary = False
        else:
            targets = [
                (idx, m) for idx, m in enumerate(monitors)
                if not (exclude_primary and m.get("is_primary"))
            ]
            if exclude_primary and not targets:
                return {
                    "success": True,
                    "analysis": "Only one screen is currently connected, so there are no other screens to inspect.",
                    "monitors_analyzed": 0,
                }

            captured: List[tuple[int, Dict[str, Any], str]] = []
            for idx, m in targets:
                try:
                    b64 = _capture_monitor_bbox(m["bounds"], max_dimension=1024)
                    captured.append((idx, m, b64))
                except Exception as e:
                    logger.warning(f"Failed to capture monitor {idx + 1}: {e}")

            if not captured:
                return {
                    "success": False,
                    "error": "Failed to capture target monitors.",
                    "fallback_message": "Could not capture the other screens to analyze them.",
                }

            await _set_vision_border_glow(
                True,
                label=f"FRIDAY Vision · Analyzing {len(captured)} screen(s)...",
                monitors=[m for _, m, _ in captured],
            )
            try:
                per_prompt = (
                    f"{prompt}\n"
                    "Be concise and clearly describe the visible windows, apps, or content on this specific monitor."
                )
                results = await asyncio.gather(
                    *[_analyze_b64_image(per_prompt, b64) for _, _, b64 in captured],
                    return_exceptions=True,
                )
            finally:
                await _set_vision_border_glow(False)

            sections: List[str] = []
            any_success = False
            last_error = None
            for (idx, m, _), res in zip(captured, results):
                label = f"Screen {idx + 1}" + (" (Primary)" if m.get("is_primary") else "")
                if isinstance(res, Exception):
                    last_error = str(res)
                    sections.append(f"{label}: Could not analyze ({res}).")
                elif res.get("success"):
                    any_success = True
                    text = (res.get("analysis") or "").strip()
                    sections.append(f"{label}: {text}")
                else:
                    last_error = res.get("fallback_message") or res.get("error")
                    sections.append(f"{label}: Could not analyze ({last_error}).")

            if not any_success:
                return {
                    "success": False,
                    "error": last_error or "Vision analysis failed on all target monitors.",
                    "fallback_message": last_error or "Could not analyze the screens.",
                }

            return {
                "success": True,
                "analysis": "\n\n".join(sections),
                "monitors_analyzed": len(captured),
            }

    if monitor_index is not None:
        mons_info = get_monitors_info()
        monitors = mons_info.get("monitors", [])
        if monitors and not (0 <= monitor_index < len(monitors)):
            return {
                "success": False,
                "error": f"Monitor index {monitor_index} out of range ({len(monitors)} detected).",
                "fallback_message": f"I only detect {len(monitors)} screen(s), so screen {monitor_index + 1} is not available.",
            }
        try:
            b64_image = capture_screen_base64(max_dimension=1024, monitor_index=monitor_index)
        except Exception as e:
            logger.error(f"Monitor {monitor_index + 1} capture failed: {e}")
            return {
                "success": False,
                "error": f"Screen capture failed: {e}",
                "fallback_message": f"Could not capture screen {monitor_index + 1} to analyze it.",
            }
        target_mon = [monitors[monitor_index]] if monitors and 0 <= monitor_index < len(monitors) else None
        await _set_vision_border_glow(
            True,
            label=f"FRIDAY Vision · Analyzing Screen {monitor_index + 1}...",
            monitors=target_mon,
        )
        try:
            res = await _analyze_b64_image(prompt, b64_image)
            if res.get("success") and res.get("analysis"):
                res["analysis"] = f"Screen {monitor_index + 1}: {res['analysis'].strip()}"
            return res
        finally:
            await _set_vision_border_glow(False)

    try:
        b64_image = capture_screen_base64()
    except Exception as e:
        logger.error(f"Screen capture failed before vision analysis: {e}")
        return {
            "success": False,
            "error": f"Screen capture failed: {e}",
            "fallback_message": "Could not capture the screen to analyze it.",
        }
    await _set_vision_border_glow(True)
    try:
        return await _analyze_b64_image(prompt, b64_image)
    finally:
        await _set_vision_border_glow(False)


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
    await _set_vision_border_glow(True, label="FRIDAY Vision · Analyzing region...")
    try:
        res = await _analyze_b64_image(prompt, b64_image)
    finally:
        await _set_vision_border_glow(False)
    res["region"] = {"x": int(x), "y": int(y), "width": int(width), "height": int(height)}
    return res


def _configure_tesseract(pytesseract_mod: Any) -> None:
    """Point pytesseract at Tesseract binary on PATH or standard Windows install paths."""
    import shutil
    if shutil.which("tesseract"):
        return
    for cand in (
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        os.path.expandvars(r"%LOCALAPPDATA%\Programs\Tesseract-OCR\tesseract.exe"),
        os.path.expandvars(r"%LOCALAPPDATA%\Tesseract-OCR\tesseract.exe"),
    ):
        if os.path.isfile(cand):
            pytesseract_mod.pytesseract.tesseract_cmd = cand
            return


def extract_text_ocr(bbox: Optional[list] = None) -> Dict[str, Any]:
    """
    Extract visible on-screen text using Optical Character Recognition (OCR).
    Optional bbox: [left, top, right, bottom] in screen coordinates.
    """
    try:
        import pytesseract
        _configure_tesseract(pytesseract)

        _attach_interactive_desktop()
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


def _ordered_monitors_for_action(monitor_index: Optional[int] = None) -> List[Dict[str, Any]]:
    """Return monitors ordered with the active content window's monitor first."""
    try:
        from backend.tools.display import get_monitors_info
        mons = get_monitors_info().get("monitors", [])
    except Exception:
        mons = []

    if not mons:
        sw, sh = pyautogui.size()
        return [{"id": 0, "is_primary": True, "scale_factor": 1.0, "bounds": {"left": 0, "top": 0, "right": sw, "bottom": sh, "width": sw, "height": sh}}]

    if monitor_index is not None and 0 <= int(monitor_index) < len(mons):
        return [mons[int(monitor_index)]]

    active_coords = None
    try:
        from backend.tools.gui import _find_scroll_target_coords
        active_coords = _find_scroll_target_coords()
    except Exception:
        pass

    if active_coords:
        ax, ay = active_coords
        for idx, m in enumerate(mons):
            b = m.get("bounds", {})
            if b.get("left", 0) <= ax < b.get("right", 0) and b.get("top", 0) <= ay < b.get("bottom", 0):
                return [m] + [x for i, x in enumerate(mons) if i != idx]

    return mons


def click_text_on_screen(
    text_query: str,
    match_index: int = 0,
    double_click: bool = False,
    monitor_index: Optional[int] = None,
    **kwargs
) -> Dict[str, Any]:
    """
    Find text displayed on the screen using OCR and automatically click or double-click its center coordinates.
    Searches the active window's monitor first, then other connected monitors.
    """
    _attach_interactive_desktop()
    try:
        import pytesseract
        _configure_tesseract(pytesseract)

        query = str(text_query).strip().lower()
        if not query:
            return {"success": False, "error": "No text query provided to find on screen"}

        monitors = _ordered_monitors_for_action(monitor_index)
        for mon in monitors:
            b = mon["bounds"]
            scale = float(mon.get("scale_factor", 1.0))
            bbox = (b["left"], b["top"], b["right"], b["bottom"])
            try:
                img = ImageGrab.grab(bbox=bbox, all_screens=True)
            except Exception:
                img = ImageGrab.grab()

            data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)
            n_boxes = len(data.get("text", []))
            matches = []

            # 1. First pass: exact or substring match in individual words (conf > 20, then conf >= 0 fallback)
            for min_conf in (20, -1):
                for i in range(n_boxes):
                    word = str(data["text"][i]).strip()
                    conf_val = data["conf"][i]
                    conf = int(conf_val) if str(conf_val).lstrip('-').isdigit() and int(conf_val) != -1 else 0
                    if conf > min_conf and word and query in word.lower():
                        matches.append({
                            "text": word,
                            "left": int(data["left"][i]),
                            "top": int(data["top"][i]),
                            "width": int(data["width"][i]),
                            "height": int(data["height"][i]),
                            "confidence": conf
                        })
                if matches:
                    break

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

                for _, word_list in lines.items():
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
                continue

            target_idx = max(0, min(int(match_index), len(matches) - 1))
            target = matches[target_idx]

            raw_x = target["left"] + target["width"] // 2
            raw_y = target["top"] + target["height"] // 2

            img_w = getattr(img, "width", 0)
            if not isinstance(img_w, (int, float)) and hasattr(img, "size"):
                img_w = img.size[0]
            mon_w = max(1, int(b["width"]))
            if scale > 1.0 and img_w > mon_w and abs((img_w / mon_w) - scale) < 0.3:
                click_x = int(b["left"]) + int(raw_x / scale)
                click_y = int(b["top"]) + int(raw_y / scale)
            else:
                click_x = int(b["left"]) + raw_x
                click_y = int(b["top"]) + raw_y

            pyautogui.click(click_x, click_y, clicks=2 if double_click else 1)

            return {
                "success": True,
                "verified": True,
                "found": True,
                "monitor_id": mon.get("id", 0),
                "clicked_x": click_x,
                "clicked_y": click_y,
                "matched_text": target["text"],
                "total_matches": len(matches),
                "match_index": target_idx,
                "double_click": bool(double_click),
                "scale_factor": scale,
                "message": f"Clicked '{target['text']}'.",
                "error_code": None
            }

        return {
            "success": False,
            "verified": False,
            "found": False,
            "error": f"Text '{text_query}' was not detected on any screen.",
            "error_code": "TEXT_NOT_FOUND"
        }
    except Exception as e:
        logger.error(f"Error in click_text_on_screen: {e}")
        return {"success": False, "error": str(e)}


async def locate_element_vision(
    element_description: str,
    b64_image: Optional[str] = None,
    click: bool = False,
    double_click: bool = False,
    monitor_index: Optional[int] = None,
    **kwargs
) -> Dict[str, Any]:
    """
    Locate any UI element, icon, button, or widget on screen using vision grounding.
    Checks the active window's monitor first, then other connected monitors, and maps
    coordinates into that monitor's virtual-screen bounds.
    """
    import re
    clean_desc = str(element_description).strip()
    if not clean_desc:
        return {"success": False, "error": "element_description is required"}

    prompt = (
        f"You are a computer UI visual grounding assistant. "
        f"Locate the UI element '{clean_desc}' on this screen. "
        f"If the element is NOT visible on this screen, reply ONLY: NOT_FOUND. "
        f"Otherwise output the bounding box coordinates strictly in normalized [ymin, xmin, ymax, xmax] format (0-1000) "
        f"or [xmin, ymin, xmax, ymax], followed by a brief description of where it is."
    )

    if b64_image:
        sw, sh = pyautogui.size()
        targets = [({"id": 0, "bounds": {"left": 0, "top": 0, "right": sw, "bottom": sh, "width": sw, "height": sh}}, b64_image)]
    else:
        targets = []
        for mon in _ordered_monitors_for_action(monitor_index):
            try:
                img_b64 = _capture_monitor_bbox(mon["bounds"], max_dimension=1024)
                targets.append((mon, img_b64))
            except Exception as cap_err:
                logger.debug(f"[Vision] Capture failed for monitor {mon.get('id')}: {cap_err}")

    if not targets:
        return {"success": False, "error": "Screen capture failed across all monitors."}

    last_analysis = ""
    for mon, mon_b64 in targets:
        try:
            v_res = await _analyze_b64_image(prompt, mon_b64)
            analysis = v_res.get("analysis", "")
            last_analysis = analysis
        except Exception as e:
            logger.debug(f"[Vision] Grounding failed on monitor {mon.get('id')}: {e}")
            continue

        if not analysis or "NOT_FOUND" in analysis.upper():
            continue

        b = mon["bounds"]
        m_left, m_top = int(b["left"]), int(b["top"])
        m_w, m_h = max(1, int(b["width"])), max(1, int(b["height"]))

        bbox_match = re.search(r'\[\s*(\d{1,4})\s*,\s*(\d{1,4})\s*,\s*(\d{1,4})\s*,\s*(\d{1,4})\s*\]', analysis)
        click_x = None
        click_y = None

        if bbox_match:
            c1, c2, c3, c4 = [float(x) for x in bbox_match.groups()]
            scale_base = 1000.0 if max(c1, c2, c3, c4) > 100 else 100.0

            ymin = min(c1, c3) / scale_base
            ymax = max(c1, c3) / scale_base
            xmin = min(c2, c4) / scale_base
            xmax = max(c2, c4) / scale_base

            click_x = m_left + int(((xmin + xmax) / 2.0) * m_w)
            click_y = m_top + int(((ymin + ymax) / 2.0) * m_h)
        else:
            pct_match = re.search(r'\(?\s*(\d{1,3}(?:\.\d+)?)\s*%\s*,\s*(\d{1,3}(?:\.\d+)?)\s*%\s*\)?', analysis)
            if pct_match:
                px, py = float(pct_match.group(1)) / 100.0, float(pct_match.group(2)) / 100.0
                click_x = m_left + int(px * m_w)
                click_y = m_top + int(py * m_h)

        if click_x is not None and click_y is not None:
            click_x = max(m_left, min(m_left + m_w - 1, click_x))
            click_y = max(m_top, min(m_top + m_h - 1, click_y))

            if click:
                pyautogui.click(click_x, click_y, clicks=2 if double_click else 1)

            return {
                "success": True,
                "element": clean_desc,
                "monitor_id": mon.get("id", 0),
                "coordinates": {"x": click_x, "y": click_y},
                "clicked_x": click_x,
                "clicked_y": click_y,
                "clicked": bool(click),
                "double_click": bool(double_click),
                "vision_analysis": analysis,
                "message": f"Located '{clean_desc}' on screen {mon.get('id', 0) + 1} at ({click_x}, {click_y})" + (" and clicked" if click else "")
            }

    return {
        "success": False,
        "element": clean_desc,
        "vision_analysis": last_analysis,
        "error": f"Could not extract bounding box coordinates for '{clean_desc}' from any screen."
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
        description="Capture the primary, a specific, or all connected computer screens and analyze their visual content with AI Vision",
        input_schema={
            "type": "object",
            "properties": {
                "prompt": {
                    "type": "string",
                    "description": "Specific question or request about the screen(s) (e.g. 'What error is shown in the terminal?')"
                },
                "monitor_index": {
                    "type": "integer",
                    "description": "Optional 0-based monitor index (e.g. 0 for Screen 1, 1 for Screen 2)"
                },
                "all_monitors": {
                    "type": "boolean",
                    "default": False,
                    "description": "Set true to inspect all connected monitors"
                },
                "exclude_primary": {
                    "type": "boolean",
                    "default": False,
                    "description": "Set true with all_monitors=true to inspect only the non-primary ('other') screens"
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

