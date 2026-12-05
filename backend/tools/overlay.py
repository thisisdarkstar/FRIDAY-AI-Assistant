"""
FRIDAY On-Screen Visual Pointer & Annotation Overlay Tools
Broadcasts transparent click-through rings, boxes, and arrows to the Electron overlay window.
"""

import logging
from typing import Any, Dict, List

logger = logging.getLogger(__name__)


async def highlight_screen_region(
    x: int,
    y: int,
    width: int = 120,
    height: int = 48,
    label: str = "",
    style: str = "ring",
    duration_ms: int = 5000,
) -> Dict[str, Any]:
    """Draw a visual ring, box, or pointer arrow over a screen coordinate in the transparent overlay."""
    from backend.server.websocket_manager import ws_manager

    annotation = {
        "x": int(x),
        "y": int(y),
        "width": max(24, int(width)),
        "height": max(24, int(height)),
        "label": str(label or "").strip(),
        "style": (style or "ring").lower(),
    }
    await ws_manager.broadcast(
        "screen_overlay",
        {
            "action": "draw",
            "annotations": [annotation],
            "duration_ms": max(800, min(30000, int(duration_ms or 5000))),
        },
    )
    return {"success": True, "highlighted": annotation}


async def point_at_text_on_screen(
    text_query: str,
    label: str = "",
    style: str = "ring",
    duration_ms: int = 5000,
) -> Dict[str, Any]:
    """Locate visible text on the screen via OCR and draw a visual ring/pointer around it without clicking."""
    q = (text_query or "").strip().lower()
    if not q:
        return {"success": False, "error": "text_query cannot be empty"}

    try:
        from PIL import ImageGrab
        import pytesseract
        from backend.tools.vision import _attach_interactive_desktop

        _attach_interactive_desktop()
        img = ImageGrab.grab()
        data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)
    except Exception as e:
        return {"success": False, "error": f"Screen OCR unavailable: {e}"}

    words = data.get("text", [])
    matches: List[Dict[str, int]] = []
    q_parts = q.split()

    for i, raw_w in enumerate(words):
        w_clean = (raw_w or "").strip().lower()
        if not w_clean:
            continue
        if q in w_clean or (len(q_parts) > 1 and w_clean == q_parts[0]):
            if len(q_parts) > 1:
                window_words = [
                    (words[j] or "").strip().lower()
                    for j in range(i, min(len(words), i + len(q_parts)))
                ]
                if " ".join(window_words) != q:
                    continue
                left = min(data["left"][j] for j in range(i, i + len(q_parts)))
                top = min(data["top"][j] for j in range(i, i + len(q_parts)))
                right = max(data["left"][j] + data["width"][j] for j in range(i, i + len(q_parts)))
                bottom = max(data["top"][j] + data["height"][j] for j in range(i, i + len(q_parts)))
                matches.append({"x": left, "y": top, "width": right - left, "height": bottom - top})
            else:
                matches.append({
                    "x": int(data["left"][i]),
                    "y": int(data["top"][i]),
                    "width": int(data["width"][i]),
                    "height": int(data["height"][i]),
                })

    if not matches:
        return {"success": False, "error": f"Could not find '{text_query}' on screen."}

    target = matches[0]
    return await highlight_screen_region(
        x=target["x"],
        y=target["y"],
        width=target["width"],
        height=target["height"],
        label=label or f"Here: {text_query}",
        style=style,
        duration_ms=duration_ms,
    )


async def clear_screen_annotations() -> Dict[str, Any]:
    """Clear all active on-screen overlay highlights, rings, and arrows."""
    from backend.server.websocket_manager import ws_manager
    await ws_manager.broadcast("screen_overlay", {"action": "clear"})
    return {"success": True, "cleared": True}


def register_overlay_tools(bridge: Any) -> None:
    """Register on-screen visual pointer and annotation overlay tools."""
    bridge.register_manual_tool(
        name="highlight_screen_region",
        description="Draw a glowing ring, bounding box, or arrow on the user's screen to visually point at a UI element or area without clicking it.",
        input_schema={
            "type": "object",
            "properties": {
                "x": {"type": "integer", "description": "Screen X coordinate (top-left of target)."},
                "y": {"type": "integer", "description": "Screen Y coordinate (top-left of target)."},
                "width": {"type": "integer", "description": "Target width in pixels (default 120)."},
                "height": {"type": "integer", "description": "Target height in pixels (default 48)."},
                "label": {"type": "string", "description": "Optional short callout label to display next to the highlight."},
                "style": {"type": "string", "enum": ["ring", "box", "arrow"], "description": "Visual annotation style (default 'ring')."},
                "duration_ms": {"type": "integer", "description": "How long to show the annotation in milliseconds (default 5000)."},
            },
            "required": ["x", "y"],
        },
        handler=highlight_screen_region,
        server_name="overlay",
    )
    bridge.register_manual_tool(
        name="point_at_text_on_screen",
        description="Find visible text or a button label on screen and draw a glowing ring/pointer around it to show the user where it is.",
        input_schema={
            "type": "object",
            "properties": {
                "text_query": {"type": "string", "description": "Visible button/menu/text label to highlight on screen."},
                "label": {"type": "string", "description": "Optional callout text to show next to the ring."},
                "style": {"type": "string", "enum": ["ring", "box", "arrow"], "description": "Visual annotation style (default 'ring')."},
                "duration_ms": {"type": "integer", "description": "Duration in milliseconds (default 5000)."},
            },
            "required": ["text_query"],
        },
        handler=point_at_text_on_screen,
        server_name="overlay",
    )
    bridge.register_manual_tool(
        name="clear_screen_annotations",
        description="Clear any active visual rings, boxes, or arrows from the screen overlay.",
        input_schema={"type": "object", "properties": {}},
        handler=clear_screen_annotations,
        server_name="overlay",
    )
