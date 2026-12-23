"""
FRIDAY Set-of-Mark (SoM) Numbered Control Overlay
Inspired by Open-Skydive's desktop/control-numbers.mjs.

Assigns numbered tags (1..48) in top-to-bottom row-clustered reading order to interactive
controls returned by `windows_probe` (or UIA fallback), so small local VLMs (e.g.
friday-vision:latest / qwen3.5) can pick `#7` instead of guessing raw (x, y) coordinates.
"""

import asyncio
import logging
import time
from typing import Any, Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

MAX_SOM_TAGS = 48
_ROW_TOLERANCE_PX = 18

# Cached last numbered snapshot for click_control_number()
_last_snapshot: Dict[str, Any] = {
    "timestamp": 0.0,
    "hwnd_title": "",
    "controls": {},  # tag_id (int) -> dict
}


def _valid_rect(bbox: Any) -> Optional[Tuple[int, int, int, int]]:
    if not bbox or len(bbox) != 4:
        return None
    l, t, r, b = (int(bbox[0]), int(bbox[1]), int(bbox[2]), int(bbox[3]))
    if r - l < 4 or b - t < 4:
        return None
    return (l, t, r, b)


def sort_in_reading_order(entries: List[Dict[str, Any]], row_tolerance_px: int = _ROW_TOLERANCE_PX) -> List[Dict[str, Any]]:
    """
    Sort controls top-to-bottom by visual rows, then left-to-right within each row.
    Row clustering avoids jitter on slightly staggered toolbars.
    """
    if len(entries) <= 1:
        return list(entries)

    def _cy(item: Dict[str, Any]) -> float:
        l, t, r, b = item["bbox"]
        return (t + b) / 2.0

    by_y = sorted(entries, key=lambda e: (_cy(e), e["bbox"][0], str(e.get("name", ""))))
    rows: List[List[Dict[str, Any]]] = []
    for item in by_y:
        cy = _cy(item)
        if not rows or abs(cy - _cy(rows[-1][0])) > row_tolerance_px:
            rows.append([item])
        else:
            rows[-1].append(item)

    ordered: List[Dict[str, Any]] = []
    for row in rows:
        row.sort(key=lambda e: (e["bbox"][0], e["bbox"][1]))
        ordered.extend(row)
    return ordered


def assign_control_numbers(
    raw_controls: List[Dict[str, Any]],
    max_tags: int = MAX_SOM_TAGS,
) -> List[Dict[str, Any]]:
    """Deduplicate overlapping control rects, sort in reading order, and assign tags 1..max_tags."""
    candidates: List[Dict[str, Any]] = []
    seen_rects = set()
    for c in raw_controls or []:
        bbox = _valid_rect(c.get("bounding_box"))
        if bbox is None:
            continue
        # Coarse 4px bucket deduplication
        bucket = (bbox[0] // 4, bbox[1] // 4, bbox[2] // 4, bbox[3] // 4)
        if bucket in seen_rects:
            continue
        seen_rects.add(bucket)
        l, t, r, b = bbox
        candidates.append({
            "name": str(c.get("name") or "").strip(),
            "type": str(c.get("type") or "Control"),
            "automation_id": str(c.get("automation_id") or ""),
            "bbox": bbox,
            "center": ((l + r) // 2, (t + b) // 2),
            "width": r - l,
            "height": b - t,
        })

    ordered = sort_in_reading_order(candidates)[:max(1, int(max_tags))]
    tagged: List[Dict[str, Any]] = []
    for idx, item in enumerate(ordered, start=1):
        entry = dict(item)
        entry["tag"] = idx
        tagged.append(entry)
    return tagged


def render_som_on_image(img: Any, tagged_controls: List[Dict[str, Any]]) -> Any:
    """Draw crisp numbered badges onto a copy of a PIL Image for VLM grounding."""
    from PIL import ImageDraw
    out = img.copy()
    draw = ImageDraw.Draw(out)
    w, h = out.size
    for item in tagged_controls:
        l, t, r, b = item["bbox"]
        tag_str = str(item["tag"])
        draw.rectangle([l, t, r, b], outline=(56, 189, 248), width=2)
        bw = max(18, 9 * len(tag_str) + 8)
        bh = 18
        bx = max(0, min(w - bw, l))
        by = max(0, min(h - bh, t - bh if t >= bh else t))
        draw.rectangle([bx, by, bx + bw, by + bh], fill=(14, 165, 233))
        draw.text((bx + 4, by + 3), tag_str, fill=(255, 255, 255))
    return out


def _broadcast_overlay(payload: Dict[str, Any]) -> None:
    try:
        from backend.server.websocket_manager import ws_manager
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            loop = None
        if loop and loop.is_running():
            asyncio.create_task(ws_manager.broadcast("screen_overlay", payload))
        else:
            asyncio.run(ws_manager.broadcast("screen_overlay", payload))
    except Exception as e:
        logger.debug(f"[SoM] Overlay broadcast skipped: {e}")


def show_numbered_controls(max_controls: int = MAX_SOM_TAGS, duration_ms: int = 8000) -> Dict[str, Any]:
    """Inspect active window controls, number them 1..48, cache snapshot, and display overlay tags."""
    from backend.tools.uia import inspect_active_window_controls
    from backend.tools.gui import _get_active_window

    res = inspect_active_window_controls()
    if not res.get("success"):
        return res

    tagged = assign_control_numbers(res.get("controls", []), max_tags=max_controls)
    active = _get_active_window()
    title = getattr(active, "title", "") if active else ""

    _last_snapshot["timestamp"] = time.time()
    _last_snapshot["hwnd_title"] = title
    _last_snapshot["controls"] = {item["tag"]: item for item in tagged}

    annotations = [
        {
            "x": item["bbox"][0],
            "y": item["bbox"][1],
            "width": item["width"],
            "height": item["height"],
            "style": "tag",
            "tag": item["tag"],
            "label": item["name"][:24],
        }
        for item in tagged
    ]
    _broadcast_overlay({
        "action": "show",
        "duration_ms": int(duration_ms),
        "annotations": annotations,
    })
    return {
        "success": True,
        "window": title,
        "count": len(tagged),
        "controls": [
            {"tag": c["tag"], "name": c["name"], "type": c["type"], "center": c["center"]}
            for c in tagged
        ],
    }


def click_control_number(tag: int, max_age_s: float = 30.0, **kwargs) -> Dict[str, Any]:
    """Click a previously numbered control tag after verifying window identity and snapshot freshness."""
    from backend.tools.gui import click_mouse, _get_active_window

    tag_id = int(tag)
    if not _last_snapshot["controls"] or (time.time() - _last_snapshot["timestamp"]) > max_age_s:
        return {
            "success": False,
            "verified": False,
            "error": "Control snapshot expired or missing. Call show_numbered_controls first.",
            "error_code": "STALE_SOM_SNAPSHOT",
        }

    item = _last_snapshot["controls"].get(tag_id)
    if not item:
        return {
            "success": False,
            "verified": False,
            "error": f"Control tag #{tag_id} not found in current snapshot.",
            "error_code": "INVALID_SOM_TAG",
        }

    expected_title = _last_snapshot.get("hwnd_title") or ""
    active = _get_active_window()
    current_title = getattr(active, "title", "") if active else ""
    if expected_title and current_title and current_title != expected_title:
        return {
            "success": False,
            "verified": False,
            "error": f"Window changed from '{expected_title}' to '{current_title}'. Re-scan controls before clicking.",
            "error_code": "STALE_TARGET_WINDOW",
        }

    cx, cy = item["center"]
    res = click_mouse(x=cx, y=cy)
    if res.get("success"):
        res["message"] = f"Clicked '{item['name'] or item['type']}'."
        res["data"] = {**(res.get("data") or {}), "tag": tag_id, "control": item}
    return res
