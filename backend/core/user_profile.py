"""
Persistent user preference store for FRIDAY.

Preferences are saved to data/user_profile.json and survive restarts.
Injected into the LLM system prompt so FRIDAY knows who it is talking to.

Usage:
    from backend.core.user_profile import get_profile

    profile = get_profile()
    profile.set("name", "Chirag")
    profile.set("city", "Mumbai")
    name = profile.get("name")           # "Chirag"
    snippet = profile.context_snippet()  # injected into system prompt
"""

from __future__ import annotations

import json
import logging
import re
import threading
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

_DATA_FILE = Path(__file__).parent.parent.parent / "data" / "user_profile.json"
_lock = threading.Lock()
_instance: "UserProfile | None" = None

# Keys whose values are injected into the FRIDAY persona prompt
_PERSONA_KEYS = (
    "name",
    "city",
    "preferred_browser",
    "preferred_editor",
    "preferred_search",
    "preferred_voice",
    "work_apps",
    "work_urls",
    "wake_time",
    "notes",
)

# Keys used internally for frequency tracking — not injected into LLM prompt
_TRACKING_KEYS = ("_app_freq", "_search_freq")


class UserProfile:
    def __init__(self) -> None:
        self._prefs: dict[str, Any] = {}
        self._load()

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------

    def _load(self) -> None:
        try:
            if _DATA_FILE.exists():
                self._prefs = json.loads(_DATA_FILE.read_text(encoding="utf-8"))
        except Exception as exc:
            logger.warning("Could not load user profile: %s", exc)

    def _save(self) -> None:
        try:
            _DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
            _DATA_FILE.write_text(json.dumps(self._prefs, indent=2), encoding="utf-8")
        except Exception as exc:
            logger.warning("Could not save user profile: %s", exc)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def get(self, key: str, default: Any = None) -> Any:
        with _lock:
            return self._prefs.get(key, default)

    def set(self, key: str, value: Any) -> None:
        with _lock:
            self._prefs[key] = value
            self._save()
        logger.info("[UserProfile] set %s = %r", key, value)

    def forget(self, key: str) -> bool:
        with _lock:
            if key in self._prefs:
                del self._prefs[key]
                self._save()
                return True
        return False

    def all(self) -> dict[str, Any]:
        with _lock:
            return dict(self._prefs)

    # ------------------------------------------------------------------
    # Frequency / usage learning
    # ------------------------------------------------------------------

    def record_app_open(self, app_name: str) -> None:
        """Increment usage count for an app. Auto-promotes top app to preferred_browser/editor."""
        if not app_name:
            return
        with _lock:
            freq: dict[str, int] = self._prefs.get("_app_freq") or {}
            freq[app_name] = freq.get(app_name, 0) + 1
            self._prefs["_app_freq"] = freq
            self._save()

    def record_search(self, provider: str) -> None:
        """Increment usage count for a search provider. Auto-promotes to preferred_search."""
        if not provider:
            return
        with _lock:
            freq: dict[str, int] = self._prefs.get("_search_freq") or {}
            freq[provider] = freq.get(provider, 0) + 1
            self._prefs["_search_freq"] = freq
            # Auto-promote if one provider dominates (>= 5 uses and leads by 3)
            if freq[provider] >= 5:
                top = max(freq, key=lambda k: freq[k])
                current = self._prefs.get("preferred_search", "")
                if top != current and freq[top] - freq.get(current, 0) >= 3:
                    self._prefs["preferred_search"] = top
                    logger.info("[UserProfile] Auto-set preferred_search=%s", top)
            self._save()

    def top_apps(self, n: int = 5) -> list[str]:
        """Return the N most-used app names."""
        with _lock:
            freq: dict[str, int] = self._prefs.get("_app_freq") or {}
        return sorted(freq, key=lambda k: freq[k], reverse=True)[:n]

    def context_snippet(self) -> str:
        """Return a short persona-injection string for the LLM system prompt."""
        lines = []
        with _lock:
            for key in _PERSONA_KEYS:
                val = self._prefs.get(key)
                if val:
                    label = key.replace("_", " ").capitalize()
                    lines.append(f"{label}: {val}")
            # Surface top apps if available and not already set as work_apps
            freq: dict[str, int] = self._prefs.get("_app_freq") or {}
            if freq and not self._prefs.get("work_apps"):
                top = sorted(freq, key=lambda k: freq[k], reverse=True)[:3]
                if top:
                    lines.append(f"Frequently used apps: {', '.join(top)}")
            # Any extra non-tracking keys
            skip = set(_PERSONA_KEYS) | set(_TRACKING_KEYS)
            for key, val in self._prefs.items():
                if key not in skip and val:
                    label = key.replace("_", " ").capitalize()
                    lines.append(f"{label}: {val}")
        if not lines:
            return ""
        return "User profile:\n" + "\n".join(f"  - {l}" for l in lines)


# ------------------------------------------------------------------
# Singleton accessor
# ------------------------------------------------------------------

def get_profile() -> UserProfile:
    global _instance
    if _instance is None:
        with _lock:
            if _instance is None:
                _instance = UserProfile()
    return _instance


# ------------------------------------------------------------------
# Natural-language extraction helpers
# ------------------------------------------------------------------

_REMEMBER_RE = re.compile(
    r"^(?:remember\s+(?:that\s+)?|save\s+(?:that\s+)?|note\s+(?:that\s+)?)"
    r"(?:my\s+)?(?P<key>[a-z][a-z\s]{1,20}?)\s+is\s+(?P<value>.+)$",
    re.IGNORECASE,
)
_FORGET_RE = re.compile(
    r"^(?:forget|remove|delete|clear)\s+(?:my\s+)?(?P<key>[a-z][a-z\s]{1,30})$",
    re.IGNORECASE,
)

# Normalize spoken key → canonical key
_KEY_ALIASES: dict[str, str] = {
    "name": "name", "my name": "name",
    "city": "city", "location": "city", "my city": "city", "my location": "city",
    "browser": "preferred_browser", "preferred browser": "preferred_browser",
    "editor": "preferred_editor", "code editor": "preferred_editor", "text editor": "preferred_editor",
    "work apps": "work_apps", "work applications": "work_apps",
    "work urls": "work_urls", "work websites": "work_urls", "work sites": "work_urls",
    "wake time": "wake_time", "wake up time": "wake_time", "wakeup time": "wake_time",
}


def _normalize_key(raw: str) -> str:
    return _KEY_ALIASES.get(raw.lower().strip(), raw.lower().strip().replace(" ", "_"))


def try_extract_remember(text: str) -> tuple[str, str] | None:
    """Parse 'remember my name is X' → ('name', 'X'). Returns None if no match."""
    m = _REMEMBER_RE.match(text.strip())
    if not m:
        return None
    key = _normalize_key(m.group("key"))
    value = m.group("value").strip(" .,")
    return key, value


def try_extract_forget(text: str) -> str | None:
    """Parse 'forget my city' → 'city'. Returns None if no match."""
    m = _FORGET_RE.match(text.strip())
    if not m:
        return None
    return _normalize_key(m.group("key"))
