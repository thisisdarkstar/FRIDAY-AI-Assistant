"""
FRIDAY Screen Privacy & Password Masking Utility
Inspired by Freefall's SecureFieldMask and password-manager window redaction.

Policy:
- Background password-manager windows (1Password, Bitwarden, KeePass, etc.) have their
  bounding boxes blacked out before screenshots are JPEG-encoded.
- Password/sensitive edit fields reported by UIA (`IsPassword=True`) are blacked out.
- When `for_cloud=True` and a password manager is the focused foreground window,
  `is_foreground_blocked()` returns True so callers fail-closed instead of leaking secrets.
"""

import logging
import os
from typing import Any, Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

PASSWORD_MANAGER_KEYWORDS: Tuple[str, ...] = (
    "1password",
    "bitwarden",
    "keepassxc",
    "keepass",
    "dashlane",
    "lastpass",
    "proton pass",
    "credential manager",
    "windows security",
    "keychain",
)

PASSWORD_MANAGER_PROCESSES: Tuple[str, ...] = (
    "1password.exe",
    "bitwarden.exe",
    "keepassxc.exe",
    "keepass.exe",
    "dashlane.exe",
    "lastpass.exe",
    "protonpass.exe",
    "credentialuibroker.exe",
)


def is_sensitive_window_title(title: str, process_name: str = "") -> bool:
    """Return True if a window title or executable belongs to a password manager or credential prompt."""
    t = (title or "").strip().lower()
    p = (process_name or "").strip().lower()
    if p and p in PASSWORD_MANAGER_PROCESSES:
        return True
    return any(kw in t for kw in PASSWORD_MANAGER_KEYWORDS)


def get_sensitive_window_rects(monitor_bounds: Optional[Dict[str, int]] = None) -> List[Dict[str, Any]]:
    """
    Enumerate visible Windows password-manager windows and return their screen bounding boxes.
    Returns list of dicts: {"bbox": (left, top, right, bottom), "title": str, "is_foreground": bool}.
    """
    if os.name != "nt":
        return []
    results: List[Dict[str, Any]] = []
    try:
        import win32gui
        import win32process

        fg_hwnd = win32gui.GetForegroundWindow()

        def _enum_cb(hwnd, _):
            if not win32gui.IsWindowVisible(hwnd):
                return
            title = win32gui.GetWindowText(hwnd) or ""
            if not title.strip():
                return
            proc_name = ""
            try:
                _, pid = win32process.GetWindowThreadProcessId(hwnd)
                if pid:
                    import psutil
                    proc_name = psutil.Process(pid).name() or ""
            except Exception:
                pass
            if not is_sensitive_window_title(title, proc_name):
                return
            try:
                left, top, right, bottom = win32gui.GetWindowRect(hwnd)
            except Exception:
                return
            if right <= left or bottom <= top:
                return
            if monitor_bounds:
                ml = int(monitor_bounds.get("left", 0))
                mt = int(monitor_bounds.get("top", 0))
                mr = int(monitor_bounds.get("right", 0))
                mb = int(monitor_bounds.get("bottom", 0))
                if right <= ml or left >= mr or bottom <= mt or top >= mb:
                    return
                left = max(0, left - ml)
                top = max(0, top - mt)
                right = max(0, right - ml)
                bottom = max(0, bottom - mt)
            results.append({
                "bbox": (int(left), int(top), int(right), int(bottom)),
                "title": title,
                "is_foreground": hwnd == fg_hwnd,
            })

        win32gui.EnumWindows(_enum_cb, None)
    except Exception as e:
        logger.debug(f"[ScreenPrivacy] Window enumeration skipped: {e}")
    return results


def get_focused_password_field_rect() -> Optional[Tuple[int, int, int, int]]:
    """Best-effort UIA check for a focused password input box on Windows."""
    if os.name != "nt":
        return None
    try:
        import uiautomation as auto
        with auto.UIAutomationInitializerInThread():
            focused = auto.GetFocusedControl()
            if not focused:
                return None
            if getattr(focused, "IsPassword", False):
                rect = getattr(focused, "BoundingRectangle", None)
                if rect and rect.right > rect.left and rect.bottom > rect.top:
                    return (int(rect.left), int(rect.top), int(rect.right), int(rect.bottom))
    except Exception as e:
        logger.debug(f"[ScreenPrivacy] UIA focused password check skipped: {e}")
    return None


def is_foreground_sensitive(sensitive_rects: Optional[List[Dict[str, Any]]] = None) -> Tuple[bool, str]:
    """Check whether the currently focused foreground window is a password manager."""
    rects = sensitive_rects if sensitive_rects is not None else get_sensitive_window_rects()
    for r in rects:
        if r.get("is_foreground"):
            return True, str(r.get("title") or "Password Manager")
    return False, ""


def mask_sensitive_regions(
    img: Any,
    *,
    monitor_bounds: Optional[Dict[str, int]] = None,
    origin: Tuple[int, int] = (0, 0),
    sensitive_rects: Optional[List[Dict[str, Any]]] = None,
    password_field_rect: Optional[Tuple[int, int, int, int]] = None,
    for_cloud: bool = True,
) -> Tuple[Any, Dict[str, Any]]:
    """
    Black out password-manager windows and focused password fields on a PIL Image.
    Returns (image, metadata) where metadata includes:
      - masked_count: int
      - blocked: bool (True if for_cloud=True and a password manager is focused)
      - reason: str
    """
    enabled = os.getenv("FRIDAY_PRIVACY_MASK", "1").strip().lower() not in ("0", "false", "no", "off")
    if not enabled or img is None:
        return img, {"masked_count": 0, "blocked": False, "reason": "disabled"}

    rects = sensitive_rects if sensitive_rects is not None else get_sensitive_window_rects(monitor_bounds=monitor_bounds)
    fg_blocked, fg_title = is_foreground_sensitive(rects)
    if for_cloud and fg_blocked:
        return img, {
            "masked_count": len(rects),
            "blocked": True,
            "reason": f"Foreground window '{fg_title}' is a password manager; cloud screenshot blocked.",
        }

    boxes_to_mask: List[Tuple[int, int, int, int]] = [r["bbox"] for r in rects if r.get("bbox")]
    pw_rect = password_field_rect if password_field_rect is not None else (
        get_focused_password_field_rect() if monitor_bounds is None and origin == (0, 0) else None
    )
    if pw_rect:
        ox, oy = origin
        boxes_to_mask.append((pw_rect[0] - ox, pw_rect[1] - oy, pw_rect[2] - ox, pw_rect[3] - oy))

    if not boxes_to_mask:
        return img, {"masked_count": 0, "blocked": False, "reason": "clean"}

    try:
        from PIL import ImageDraw
        out = img.copy()
        draw = ImageDraw.Draw(out)
        w, h = out.size
        masked = 0
        for (l, t, r, b) in boxes_to_mask:
            cl = max(0, min(w, int(l)))
            ct = max(0, min(h, int(t)))
            cr = max(0, min(w, int(r)))
            cb = max(0, min(h, int(b)))
            if cr > cl and cb > ct:
                draw.rectangle([cl, ct, cr, cb], fill=(0, 0, 0))
                masked += 1
        return out, {"masked_count": masked, "blocked": False, "reason": "masked"}
    except Exception as e:
        logger.debug(f"[ScreenPrivacy] Failed to draw privacy mask: {e}")
        return img, {"masked_count": 0, "blocked": False, "reason": f"error: {e}"}
