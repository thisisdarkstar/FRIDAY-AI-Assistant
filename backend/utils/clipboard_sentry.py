"""
FRIDAY Opt-In Clipboard Sentry
Monitors the Windows clipboard in the background (when enabled) for tracebacks,
JSON, SQL, or code snippets, and notifies the HUD with a non-intrusive suggestion.
"""

import asyncio
import json
import logging
import re
import threading
import time
from typing import Optional

logger = logging.getLogger(__name__)


class ClipboardSentry:
    def __init__(self) -> None:
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._loop: Optional[asyncio.AbstractEventLoop] = None
        self._last_clip = ""

    @property
    def is_running(self) -> bool:
        return self._running

    @staticmethod
    def classify_content(text: str) -> Optional[str]:
        """Classify technical clipboard content worth offering quick help on."""
        t = (text or "").strip()
        if len(t) < 15 or len(t) > 12000:
            return None

        if (
            "Traceback (most recent call last):" in t
            or ("Exception:" in t and "\n" in t)
            or ("Error:" in t and "\n" in t)
        ):
            return "error_traceback"

        if (t.startswith("{") and t.endswith("}")) or (t.startswith("[") and t.endswith("]")):
            try:
                json.loads(t)
                return "json_data"
            except Exception:
                pass

        if re.search(r"^\s*(SELECT|INSERT|UPDATE|DELETE|CREATE|ALTER|DROP)\s+", t, re.IGNORECASE):
            return "sql_query"

        if any(k in t for k in ("def ", "class ", "function ", "import ", "const ", "async def ")) and "\n" in t:
            return "code_snippet"

        return None

    def start(self, loop: Optional[asyncio.AbstractEventLoop] = None) -> None:
        if self._running:
            return
        self._loop = loop or asyncio.get_event_loop()
        self._running = True
        self._thread = threading.Thread(target=self._monitor_loop, daemon=True, name="ClipboardSentry")
        self._thread.start()
        logger.info("[ClipboardSentry] Started background clipboard monitor.")

    def stop(self) -> None:
        self._running = False
        logger.info("[ClipboardSentry] Stopped background clipboard monitor.")

    def _emit_suggestion(self, category: str, text: str) -> None:
        from backend.server.websocket_manager import ws_manager
        preview = text.strip().replace("\r\n", " ").replace("\n", " ")[:110]
        payload = {
            "category": category,
            "preview": preview,
            "content": text[:4000],
        }
        if self._loop and self._loop.is_running():
            asyncio.run_coroutine_threadsafe(
                ws_manager.broadcast("clipboard_suggestion", payload),
                self._loop,
            )

    def _monitor_loop(self) -> None:
        import pyperclip
        try:
            self._last_clip = (pyperclip.paste() or "").strip()
        except Exception:
            self._last_clip = ""

        while self._running:
            time.sleep(1.5)
            try:
                current = (pyperclip.paste() or "").strip()
                if current and current != self._last_clip:
                    self._last_clip = current
                    cat = self.classify_content(current)
                    if cat:
                        self._emit_suggestion(cat, current)
            except Exception:
                pass


clipboard_sentry = ClipboardSentry()
