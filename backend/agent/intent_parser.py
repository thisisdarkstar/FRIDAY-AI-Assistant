"""
FRIDAY Semantic Intent & Slot Parsing Engine
Extracts precise domains, actions, targets, host applications, and parameter slots
from natural language commands (e.g. "open youtube on brave", "move tab to the right", "go to tab 3").
"""

from dataclasses import dataclass, field
import logging
import re
import urllib.parse
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

# Known Browser Identifiers and Executables
BROWSER_IDENTIFIERS = {
    "brave": "brave.exe",
    "brave browser": "brave.exe",
    "chrome": "chrome.exe",
    "google chrome": "chrome.exe",
    "edge": "msedge.exe",
    "microsoft edge": "msedge.exe",
    "msedge": "msedge.exe",
    "firefox": "firefox.exe",
    "mozilla firefox": "firefox.exe",
    "opera": "opera.exe",
    "vivaldi": "vivaldi.exe",
    "safari": "safari.exe",
}

# Common Desktop App Identifiers
DESKTOP_APP_IDENTIFIERS = {
    "notepad": "notepad.exe",
    "calculator": "calc.exe",
    "calc": "calc.exe",
    "word": "winword.exe",
    "ms word": "winword.exe",
    "excel": "excel.exe",
    "ms excel": "excel.exe",
    "powerpoint": "powerpnt.exe",
    "vscode": "code.cmd",
    "code": "code.cmd",
    "visual studio code": "code.cmd",
    "vlc": "vlc.exe",
    "vlc media player": "vlc.exe",
    "spotify": "spotify:",
    "whatsapp": "whatsapp:",
    "telegram": "tg:",
    "discord": "discord:",
    "slack": "slack:",
    "terminal": "wt.exe",
    "cmd": "cmd.exe",
    "powershell": "powershell.exe",
    "paint": "mspaint.exe",
    "file explorer": "explorer.exe",
    "explorer": "explorer.exe",
    "settings": "ms-settings:",
    "task manager": "taskmgr.exe",
    "taskmgr": "taskmgr.exe",
}

WEB_SERVICES = {
    "youtube": "https://www.youtube.com",
    "google": "https://www.google.com",
    "github": "https://www.github.com",
    "reddit": "https://www.reddit.com",
    "twitter": "https://www.x.com",
    "x": "https://www.x.com",
    "gmail": "https://mail.google.com",
    "chatgpt": "https://chatgpt.com",
    "claude": "https://claude.ai",
    "netflix": "https://www.netflix.com",
    "instagram": "https://www.instagram.com",
    "facebook": "https://www.facebook.com",
    "linkedin": "https://www.linkedin.com",
    "amazon": "https://www.amazon.com",
    "maps": "https://maps.google.com",
    "google maps": "https://maps.google.com",
    "wikipedia": "https://en.wikipedia.org",
    "spotify web": "https://open.spotify.com",
    "twitch": "https://www.twitch.tv",
    "tube": "https://www.youtube.com",
    "yt": "https://www.youtube.com",
}


@dataclass
class ParsedIntent:
    """Structured semantic representation of a parsed user command."""
    domain: str             # "browser", "app", "window", "media", "system", "email", "document", "research", "file"
    action: str             # "open", "close", "focus", "search", "navigate", "reopen_tab", "new_tab", etc.
    target: str             # Primary entity, e.g. "youtube", "notepad", "https://...", "report.docx"
    target_app: Optional[str] = None  # Specific host application, e.g. "brave", "chrome", "edge"
    parameters: Dict[str, Any] = field(default_factory=dict)
    confidence: float = 1.0


class SemanticIntentParser:
    """Parses natural language commands into structured slot-filled intents."""

    def parse(self, text: str) -> Optional[ParsedIntent]:
        if not text:
            return None

        # Strip trailing punctuation from STT/voice input (e.g. "Open YouTube on Brave browser." -> "Open YouTube on Brave browser")
        clean = re.sub(r'[\.\!\?\,\;\:]+$', '', text.strip()).strip()
        lower = clean.lower()

        # 0. Compound Sequential Launcher ("open brave then play tiki tiki on youtube")
        compound_intent = self._parse_compound_browser_command(lower, clean)
        if compound_intent:
            return compound_intent

        # 1. Rich Media Playback ("play tiki tiki on youtube on brave", "open cocomelon on youtube", etc.)
        media_play_intent = self._parse_media_playback(lower, clean)
        if media_play_intent:
            return media_play_intent

        # 2. System Power & Critical Controls
        sys_intent = self._parse_system_control(lower, clean)
        if sys_intent:
            return sys_intent

        # 3. Browser Tab Manipulation (close, reopen, new, shift, jump, mute, reload)
        tab_intent = self._parse_tab_manipulation(lower, clean)
        if tab_intent:
            return tab_intent

        # 4. Window Management (minimize, maximize, restore, focus, snap, show desktop)
        win_intent = self._parse_window_management(lower, clean)
        if win_intent:
            return win_intent

        # 5. Media Controls (play, pause, next, prev, volume)
        media_intent = self._parse_media_control(lower, clean)
        if media_intent:
            return media_intent

        # 6. Targeted Launch ("open X on Y", "open X in Y", "search X on Y using Z")
        target_launch = self._parse_targeted_launch(lower, clean)
        if target_launch:
            return target_launch

        # 6. Email Commands ("send email to X", "check my emails")
        email_intent = self._parse_email(lower, clean)
        if email_intent:
            return email_intent

        # 7. Document & File Mutations ("merge pdfs", "append to docx", etc.)
        doc_intent = self._parse_document_mutation(lower, clean)
        if doc_intent:
            return doc_intent

        return None

    def _parse_system_control(self, lower: str, raw: str) -> Optional[ParsedIntent]:
        # Lock
        if re.search(r'^(?:lock\s+(?:the\s+)?(?:pc|computer|screen|workstation|windows)|lock\s+my\s+(?:pc|computer|screen))$', lower):
            return ParsedIntent(domain="system", action="lock", target="workstation")

        # Sleep
        if re.search(r'^(?:put\s+(?:the\s+)?(?:pc|computer|system)\s+to\s+sleep|sleep\s+(?:the\s+)?(?:pc|computer|system)|sleep\s+pc)$', lower):
            return ParsedIntent(domain="system", action="sleep", target="system")

        # Shutdown / Power Off (Critical confirmation needed)
        if re.search(r'^(?:shut\s*down|power\s*off|turn\s*off)\s+(?:the\s+)?(?:pc|computer|system)$', lower):
            return ParsedIntent(domain="system", action="shutdown", target="system", parameters={"requires_confirmation": True})

        # Restart / Reboot (Critical confirmation needed)
        if re.search(r'^(?:restart|reboot)\s+(?:the\s+)?(?:pc|computer|system)$', lower):
            return ParsedIntent(domain="system", action="restart", target="system", parameters={"requires_confirmation": True})

        # Cancel Shutdown
        if re.search(r'^(?:cancel|abort)\s+(?:the\s+)?(?:shutdown|restart)$', lower):
            return ParsedIntent(domain="system", action="cancel_shutdown", target="system")

        return None

    def _parse_tab_manipulation(self, lower: str, raw: str) -> Optional[ParsedIntent]:
        # Reopen closed tab (Ctrl+Shift+T)
        if re.search(r'^(?:reopen|restore|undo\s+close)\s+(?:the\s+)?(?:closed\s+|last\s+)?tab$', lower) or lower in ("reopen tab", "undo close tab", "reopen closed tab"):
            return ParsedIntent(domain="browser", action="reopen_tab", target="current_browser")

        # New tab (Ctrl+T)
        m_new_tab = re.search(r'^(?:open\s+(?:a\s+)?new\s+tab|new\s+tab)(?:\s+(?:with|for|navigating\s+to|going\s+to)\s+(.+))?$', lower)
        if m_new_tab:
            dest_url = m_new_tab.group(1).strip() if m_new_tab.group(1) else None
            return ParsedIntent(domain="browser", action="new_tab", target="current_browser", parameters={"url": dest_url})

        # Shift / Move tab (Ctrl+Shift+PageUp / Ctrl+Shift+PageDown)
        m_shift = re.search(r'^(?:shift|move)\s+(?:the\s+)?tab\s+(?:to\s+the\s+)?(left|right|back|forward)$', lower)
        if not m_shift:
            m_shift = re.search(r'^shift\s+tab(?:\s+(left|right))?$', lower)
        if m_shift:
            direction = (m_shift.group(1) or "left").lower()
            norm_dir = "left" if direction in ("left", "back") else "right"
            return ParsedIntent(domain="browser", action="shift_tab", target="current_browser", parameters={"direction": norm_dir})

        # Next / Previous tab (Ctrl+Tab / Ctrl+Shift+Tab)
        if re.search(r'^(?:switch\s+to\s+|go\s+to\s+)?next\s+tab$', lower):
            return ParsedIntent(domain="browser", action="next_tab", target="current_browser")
        if re.search(r'^(?:switch\s+to\s+|go\s+to\s+)?(?:previous|prev)\s+tab$', lower):
            return ParsedIntent(domain="browser", action="prev_tab", target="current_browser")

        # Jump to specific tab index (Ctrl+1 .. Ctrl+9)
        m_jump = re.search(r'^(?:go\s+to|switch\s+to|jump\s+to|open)\s+tab\s+(\d+|first|second|third|fourth|fifth|last)$', lower)
        if m_jump:
            raw_idx = m_jump.group(1).lower()
            word_map = {"first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5, "last": 9}
            idx = word_map.get(raw_idx, None)
            if idx is None:
                try:
                    idx = int(raw_idx)
                except ValueError:
                    idx = 1
            idx = max(1, min(9, idx))
            return ParsedIntent(domain="browser", action="jump_tab", target="current_browser", parameters={"index": idx})

        # Mute / Unmute tab (Ctrl+M)
        if re.search(r'^(?:mute|unmute|silence)\s+(?:the\s+)?(?:current\s+)?tab$', lower):
            return ParsedIntent(domain="browser", action="mute_tab", target="current_browser")

        # Duplicate tab
        if re.search(r'^(?:duplicate|clone)\s+(?:the\s+)?(?:current\s+)?tab$', lower):
            return ParsedIntent(domain="browser", action="duplicate_tab", target="current_browser")

        # Reload / Refresh tab
        if re.search(r'^(?:reload|refresh)\s+(?:the\s+)?(?:page|tab|browser)$', lower):
            return ParsedIntent(domain="browser", action="reload_tab", target="current_browser")

        # Close specific site tab or current tab
        if re.search(r'^(?:close|exit)\s+(?:the\s+)?(?:current\s+)?tab$', lower):
            return ParsedIntent(domain="browser", action="close_tab", target="current")

        m_close_site = re.search(r'^(?:close|exit)\s+(?:the\s+)?([a-z0-9\.\-]+?)(?:\s+tab|\s+page|\s+website)?$', lower)
        if m_close_site:
            site = m_close_site.group(1).strip()
            if site in WEB_SERVICES or any(site.endswith(ext) for ext in (".com", ".org", ".net", ".io", ".tv")):
                return ParsedIntent(domain="browser", action="close_tab", target=site)

        return None

    def _parse_window_management(self, lower: str, raw: str) -> Optional[ParsedIntent]:
        # Show Desktop / Minimize All
        if re.search(r'^(?:show\s+desktop|minimize\s+all(?:\s+windows)?|hide\s+all(?:\s+windows)?)$', lower):
            return ParsedIntent(domain="window", action="show_desktop", target="desktop")

        # Maximize
        m_max = re.search(r'^maximize(?:\s+(?:the\s+)?(.+?)(?:\s+window)?)?$', lower)
        if m_max:
            target = (m_max.group(1) or "active").strip()
            return ParsedIntent(domain="window", action="maximize", target=target)

        # Minimize
        m_min = re.search(r'^minimize(?:\s+(?:the\s+)?(.+?)(?:\s+window)?)?$', lower)
        if m_min:
            target = (m_min.group(1) or "active").strip()
            return ParsedIntent(domain="window", action="minimize", target=target)

        # Restore
        m_rest = re.search(r'^restore(?:\s+(?:the\s+)?(.+?)(?:\s+window)?)?$', lower)
        if m_rest:
            target = (m_rest.group(1) or "active").strip()
            return ParsedIntent(domain="window", action="restore", target=target)

        # Focus / Switch to window
        m_focus = re.search(r'^(?:focus|switch\s+to|bring\s+up)\s+(?:the\s+)?(.+?)(?:\s+window)?$', lower)
        if m_focus:
            target = m_focus.group(1).strip()
            if target not in ("next tab", "prev tab", "previous tab", "tab"):
                return ParsedIntent(domain="window", action="focus", target=target)

        # Snapping ("snap X to left", "snap to right", "snap discord to left on monitor 2")
        m_snap = re.search(
            r'snap(?:\s+(?:the\s+)?(.+?))?\s+to\s+(left|right|top|bottom|maximize|quadrant\s+\d)(?:\s+on\s+monitor\s+(\d+))?$',
            lower
        )
        if m_snap:
            target_win = (m_snap.group(1) or "active").strip()
            pos = m_snap.group(2).strip()
            mon = int(m_snap.group(3)) if m_snap.group(3) else None
            return ParsedIntent(
                domain="window",
                action="snap",
                target=target_win,
                parameters={"position": pos, "monitor_index": mon}
            )

        return None

    def _parse_media_control(self, lower: str, raw: str) -> Optional[ParsedIntent]:
        # Play / Pause
        if lower in ("play", "pause", "resume", "toggle play", "toggle playback", "play pause", "media play", "media pause"):
            return ParsedIntent(domain="media", action="play_pause", target="media")

        # Next track
        if lower in ("next track", "next song", "skip song", "skip track", "next"):
            return ParsedIntent(domain="media", action="next_track", target="media")

        # Previous track
        if lower in ("previous track", "prev track", "previous song", "prev song", "go back song"):
            return ParsedIntent(domain="media", action="prev_track", target="media")

        # Stop
        if lower in ("stop media", "stop music", "stop song", "stop playback"):
            return ParsedIntent(domain="media", action="stop", target="media")

        # What's playing? (Media Telemetry)
        if re.search(r'^(?:what(?:[\'\s]s)?\s+(?:playing|song\s+is\s+this|is\s+playing|track\s+is\s+this)|current\s+song|now\s+playing)$', lower):
            return ParsedIntent(domain="media", action="get_now_playing", target="media")

        # Master Volume Set
        m_vol_set = re.search(r'^(?:set\s+)?volume\s+(?:to\s+)?(\d+)%?$', lower)
        if m_vol_set:
            val = int(m_vol_set.group(1))
            return ParsedIntent(domain="media", action="set_volume", target="system", parameters={"level": val})

        # Volume change (up / down)
        m_vol_chg = re.search(r'^(?:turn\s+)?volume\s+(up|down)(?:\s+by\s+(\d+)%?)?$', lower)
        if m_vol_chg:
            direction = m_vol_chg.group(1)
            delta = int(m_vol_chg.group(2)) if m_vol_chg.group(2) else 10
            actual_delta = delta if direction == "up" else -delta
            return ParsedIntent(domain="media", action="change_volume", target="system", parameters={"delta": actual_delta})

        # Mute / Unmute
        if lower in ("mute volume", "mute audio", "mute sound", "mute pc", "mute"):
            return ParsedIntent(domain="media", action="mute", target="system")
        if lower in ("unmute volume", "unmute audio", "unmute sound", "unmute"):
            return ParsedIntent(domain="media", action="unmute", target="system")

        # App-specific volume (e.g. "mute discord", "set spotify volume to 40", "turn down chrome")
        m_app_vol = re.search(r'^(?:set\s+)?([a-zA-Z0-9]+)\s+volume\s+(?:to\s+)?(\d+)%?$', lower)
        if m_app_vol:
            app_name = m_app_vol.group(1)
            if app_name not in ("system", "master", "the"):
                lvl = int(m_app_vol.group(2))
                return ParsedIntent(domain="media", action="set_app_volume", target=app_name, parameters={"level": lvl})

        return None

    def _parse_compound_browser_command(self, lower: str, raw: str) -> Optional[ParsedIntent]:
        """
        Parses compound sequential browser & media commands like:
        - "open youtube on brave and play cocomelon"
        - "open youtube on brave then play cocomelon"
        - "open youtube and play cocomelon on brave"
        - "open youtube and play cocomelon"
        - "open brave then play tiki tiki on youtube"
        - "open chrome and then go to reddit"
        - "open brave and search quantum computing on google"
        - "go to youtube on brave and search for lo-fi beats"
        """
        # Form 1: Open <Service> on <Browser> and/then <Action> <Query>
        # e.g. "open youtube on brave and play cocomelon", "go to youtube in chrome and search funny cats"
        m_svc_br = re.search(
            r'^(?:open|launch|start|go\s+to)\s+(youtube|yt|spotify|reddit|google|github|twitter|wikipedia|[a-zA-Z0-9\.\-_]+)'
            r'(?:\s+web|\s+website)?\s+(?:on|in|using|with)\s+(brave|chrome|edge|msedge|firefox|opera|vivaldi)(?:\s+browser)?'
            r'\s+(?:then|and\s+then|and|,)\s*(?:search\s+for|search|play|listen\s+to|watch|look\s+for|start)?\s*(.+)$',
            lower
        )
        if m_svc_br:
            svc = m_svc_br.group(1).lower().strip()
            br = m_svc_br.group(2).lower().strip()
            query_part = m_svc_br.group(3).strip()

            clean_query = re.sub(r'^(?:for|the\s+song|the\s+video|the\s+track)\s+', '', query_part).strip()
            clean_query = re.sub(r'\s+(?:and\s+)?(?:play\s+it|play|start\s+it|start)$', '', clean_query).strip()
            if not clean_query:
                clean_query = query_part

            if svc in ("youtube", "yt"):
                return ParsedIntent(
                    domain="media",
                    action="play_youtube",
                    target=clean_query,
                    target_app=br,
                    parameters={
                        "query": clean_query,
                        "platform": "youtube",
                        "browser": br,
                        "executable": BROWSER_IDENTIFIERS.get(br, f"{br}.exe")
                    }
                )
            elif svc in ("google", "duckduckgo", "bing"):
                encoded_q = urllib.parse.quote_plus(clean_query)
                return ParsedIntent(
                    domain="browser",
                    action="search_on_browser",
                    target=f"https://www.google.com/search?q={encoded_q}",
                    target_app=br,
                    parameters={"query": clean_query, "browser": br, "executable": BROWSER_IDENTIFIERS.get(br, f"{br}.exe")}
                )
            else:
                # Any other web service
                return ParsedIntent(
                    domain="browser",
                    action="navigate_on_browser",
                    target=WEB_SERVICES.get(svc, f"https://{svc}.com"),
                    target_app=br,
                    parameters={"query": clean_query, "browser": br, "executable": BROWSER_IDENTIFIERS.get(br, f"{br}.exe")}
                )

        # Form 2: Open <Service> and/then <Action> <Query> (with optional browser at end)
        # e.g. "open youtube and play cocomelon on brave", "open youtube and play cocomelon", "go to youtube and search for lo-fi"
        m_svc_action = re.search(
            r'^(?:open|launch|start|go\s+to)\s+(youtube|yt|spotify|reddit|google|github|twitter|wikipedia|[a-zA-Z0-9\.\-_]+)'
            r'(?:\s+web|\s+website)?\s+(?:then|and\s+then|and|,)\s*(?:search\s+for|search|play|listen\s+to|watch|look\s+for|start)\s+(.+)$',
            lower
        )
        if m_svc_action:
            svc = m_svc_action.group(1).lower().strip()
            tail = m_svc_action.group(2).strip()

            target_browser = None
            m_tail_br = re.search(r'[\.\,\s]+(?:on|in|using|with)\s*(brave|chrome|edge|msedge|firefox|opera|vivaldi)(?:\s+browser)?$', tail)
            if m_tail_br:
                target_browser = m_tail_br.group(1).strip()
                tail = tail[:m_tail_br.start()].strip()

            clean_query = re.sub(r'^(?:for|the\s+song|the\s+video|the\s+track)\s+', '', tail).strip()
            clean_query = re.sub(r'\s+(?:and\s+)?(?:play\s+it|play|start\s+it|start)$', '', clean_query).strip()
            if not clean_query:
                clean_query = tail

            if svc in ("youtube", "yt"):
                return ParsedIntent(
                    domain="media",
                    action="play_youtube",
                    target=clean_query,
                    target_app=target_browser,
                    parameters={
                        "query": clean_query,
                        "platform": "youtube",
                        "browser": target_browser,
                        "executable": BROWSER_IDENTIFIERS.get(target_browser) if target_browser else None
                    }
                )

        # Form 3: Open <Browser> then/and <Sub-command>
        # e.g. "open brave then play tiki tiki on youtube", "open brave and play cocomelon"
        m_compound = re.search(
            r'^(?:open|launch|start)\s+(brave|chrome|edge|msedge|firefox|opera|vivaldi)(?:\s+browser)?\s+(?:then|and\s+then|and|,)\s+(.+)$',
            lower
        )
        if m_compound:
            br = m_compound.group(1).strip()
            sub_cmd = m_compound.group(2).strip()

            # 1. Try rich media playback on the specified browser (e.g. "play tiki tiki on youtube", "play cocomelon")
            media_intent = self._parse_media_playback(sub_cmd, sub_cmd)
            if media_intent:
                media_intent.target_app = br
                media_intent.parameters["browser"] = br
                media_intent.parameters["executable"] = BROWSER_IDENTIFIERS.get(br, f"{br}.exe")
                return media_intent

            # If sub_cmd is "play X" or "search for X" without explicit youtube
            m_play_sub = re.search(r'^(?:play|listen\s+to|watch)\s+(.+)$', sub_cmd)
            if m_play_sub:
                clean_query = re.sub(r'^(?:for|the\s+song|the\s+video|the\s+track)\s+', '', m_play_sub.group(1)).strip()
                return ParsedIntent(
                    domain="media",
                    action="play_youtube",
                    target=clean_query,
                    target_app=br,
                    parameters={
                        "query": clean_query,
                        "platform": "youtube",
                        "browser": br,
                        "executable": BROWSER_IDENTIFIERS.get(br, f"{br}.exe")
                    }
                )

            # 2. Try targeted launch or search on the specified browser (e.g. "open youtube", "go to reddit")
            targeted = self._parse_targeted_launch(f"{sub_cmd} on {br}", raw)
            if targeted:
                return targeted

            # 3. Fallback: targeted browser navigation
            clean_sub = sub_cmd.replace("open ", "").replace("go to ", "").strip()
            target_url = WEB_SERVICES.get(clean_sub)
            if not target_url and any(clean_sub.startswith(p) for p in ("http://", "https://", "www.")):
                target_url = clean_sub if clean_sub.startswith("http") else f"https://{clean_sub}"
            elif not target_url and any(clean_sub.endswith(ext) for ext in (".com", ".org", ".net", ".io", ".dev", ".tv", ".ai")):
                target_url = f"https://{clean_sub}"

            return ParsedIntent(
                domain="browser",
                action="navigate_on_browser",
                target=target_url or clean_sub,
                target_app=br,
                parameters={"executable": BROWSER_IDENTIFIERS.get(br, f"{br}.exe"), "browser": br, "url": target_url or clean_sub}
            )

        return None

    def _parse_media_playback(self, lower: str, raw: str) -> Optional[ParsedIntent]:
        """
        Parses rich media playback and YouTube search intents such as:
        - "play tiki tiki on youtube on brave"
        - "play tiki tiki funk on youtube. brave."
        - "play tiki tiki on youtube in brave"
        - "play tiki tiki on youtube"
        - "play cocomelon on brave"
        - "search cocomelon on youtube and play it"
        - "search cocomelon on youtube on brave and play it"
        - "open cocomelon on youtube"
        - "pokémon on youtube"
        """
        # Extract optional browser qualifier anywhere in string
        target_browser = None
        clean_text = lower

        # Check end of string: "on brave", "in chrome", ". brave.", "on brave browser"
        m_br = re.search(r'[\.\,\s]+(?:on|in|using|with)?\s*(brave|chrome|edge|msedge|firefox|opera|vivaldi)(?:\s+browser)?[\.\s]*$', clean_text)
        if m_br:
            target_browser = m_br.group(1).strip()
            clean_text = clean_text[:m_br.start()].strip()
        else:
            # Check middle of string: "play cocomelon on brave on youtube"
            m_br_mid = re.search(r'\b(?:on|in|using|with)\s+(brave|chrome|edge|msedge|firefox|opera|vivaldi)(?:\s+browser)?\b', clean_text)
            if m_br_mid:
                target_browser = m_br_mid.group(1).strip()
                clean_text = (clean_text[:m_br_mid.start()] + " " + clean_text[m_br_mid.end():]).strip()

        # Clean trailing punctuation
        clean_text = re.sub(r'[\.\!\?\,\;\:]+$', '', clean_text).strip()

        # Must mention youtube/yt OR specify a browser with play/listen/watch
        has_yt = bool(re.search(r'\b(?:youtube|yt)\b', clean_text))
        is_play_cmd = bool(re.search(r'^(?:(?:i\s+want\s+you\s+to|please)\s+)?(?:play|listen\s+to|put\s+on|watch)\b', clean_text))

        if not (has_yt or (target_browser and is_play_cmd)):
            return None

        # Pattern 1: Action + query + optional "on/in youtube" (+ optional "and play it")
        m_play = re.search(
            r'^(?:(?:i\s+want\s+you\s+to|please)\s+)?(?:play|listen\s+to|put\s+on|open|search\s+for|search|find|watch)\s+(.+?)(?:\s+(?:on|in)\s+(?:youtube|yt)(?:\s+web\s+browser)?)?(?:\s+(?:and\s+)?(?:play\s+it|play|start\s+it|start))?$',
            clean_text
        )
        if m_play:
            raw_query = m_play.group(1).strip()
            # Clean filler words
            clean_query = re.sub(r'^(?:for|the\s+song|the\s+video|the\s+track)\s+', '', raw_query).strip()
            clean_query = re.sub(r'\s+(?:on|in)\s+(?:youtube|yt).*$', '', clean_query).strip()
            clean_query = re.sub(r'\s+(?:song|video|track)$', '', clean_query).strip()
            if not clean_query:
                clean_query = raw_query

            # CRITICAL GUARD: If query is just a site name or filler, it is a site navigation, NOT a video
            if clean_query.lower() in ("youtube", "yt", "youtube.com", "the web", "browser", "it", "this"):
                return None
            if clean_query.lower() in ("next", "pause", "resume", "stop", "volume"):
                return None

            return ParsedIntent(
                domain="media",
                action="play_youtube",
                target=clean_query,
                target_app=target_browser,
                parameters={
                    "query": clean_query,
                    "platform": "youtube",
                    "browser": target_browser,
                    "executable": BROWSER_IDENTIFIERS.get(target_browser) if target_browser else None
                }
            )

        # Pattern 2: Terse / clipped query + "on youtube" (e.g. "cocomelon on youtube", "pokémon on youtube")
        m_terse = re.search(r'^(.+?)\s+(?:on|in)\s+(?:youtube|yt)(?:\s+web\s+browser)?$', clean_text)
        if m_terse:
            raw_query = m_terse.group(1).strip()
            if raw_query.lower() not in ("open", "play", "search", "go to", "youtube", "yt"):
                clean_query = re.sub(r'^(?:for|the\s+song|the\s+video)\s+', '', raw_query).strip()
                if clean_query.lower() not in ("open", "play", "search", "go to", "youtube", "yt"):
                    return ParsedIntent(
                        domain="media",
                        action="play_youtube",
                        target=clean_query,
                        target_app=target_browser,
                        parameters={
                            "query": clean_query,
                            "platform": "youtube",
                            "browser": target_browser,
                            "executable": BROWSER_IDENTIFIERS.get(target_browser) if target_browser else None
                        }
                    )

        return None

    def _parse_targeted_launch(self, lower: str, raw: str) -> Optional[ParsedIntent]:
        """
        Parses targeted commands like:
        - "open youtube on brave"
        - "open reddit in chrome"
        - "open https://google.com on edge"
        - "search quantum computing on google using brave"
        - "open report.docx with word"
        """
        # Pattern 1: Targeted Browser/App Launch: "(open/launch/start/run)? <target> on/in/with/using <app> (browser/app)?"
        m_target = re.search(
            r'^(?:(open|launch|start|run)\s+)?(.+?)\s+(?:on|in|with|using)\s+([a-zA-Z0-9\s]+?)(?:\s+browser|\s+app)?$',
            lower
        )
        if m_target and not re.search(r'\b(?:and|then)\b', lower) and not lower.startswith((
            "set ", "remind ", "timer ", "alarm ", "play ", "pause ", "stop ", "check ",
            "send ", "mail ", "email ", "create ", "make ", "merge ", "convert "
        )):
            verb = m_target.group(1)
            target_entity = m_target.group(2).strip()
            specified_app = m_target.group(3).strip()

            clean_app = re.sub(r'\s+(?:browser|app)$', '', specified_app).strip()

            # If specified app is YouTube, delegate directly to media playback
            if clean_app in ("youtube", "yt"):
                media_intent = self._parse_media_playback(lower, raw)
                if media_intent:
                    return media_intent

            # Disambiguate whether specified_app is a known browser or application
            browser_bin = BROWSER_IDENTIFIERS.get(clean_app) or BROWSER_IDENTIFIERS.get(specified_app)
            desktop_bin = DESKTOP_APP_IDENTIFIERS.get(clean_app) or DESKTOP_APP_IDENTIFIERS.get(specified_app)

            # If there was NO explicit verb (open/launch/start/run):
            # Require that clean_app is a recognized browser or desktop app
            if not verb and not browser_bin and not desktop_bin:
                pass
            elif lower.startswith(("search ", "find ", "google ")):
                # If query starts with search, let Pattern 2 or multi-step planners handle it
                pass
            else:
                # Check if target is a web service or URL
                clean_entity = target_entity.lower().strip()
                if clean_entity in ("tube", "yt"):
                    clean_entity = "youtube"
                target_url = WEB_SERVICES.get(clean_entity)
                if not target_url and any(target_entity.startswith(p) for p in ("http://", "https://", "www.")):
                    target_url = target_entity if target_entity.startswith("http") else f"https://{target_entity}"
                elif not target_url and any(target_entity.endswith(ext) for ext in (".com", ".org", ".net", ".io", ".dev", ".tv", ".ai")):
                    target_url = f"https://{target_entity}"

                if browser_bin:
                    return ParsedIntent(
                        domain="browser",
                        action="navigate_on_browser",
                        target=target_url or target_entity,
                        target_app=clean_app,
                        parameters={"executable": browser_bin, "url": target_url or target_entity, "browser": clean_app}
                    )

                if verb or desktop_bin:
                    return ParsedIntent(
                        domain="app",
                        action="open_with_app",
                        target=target_entity,
                        target_app=clean_app,
                        parameters={"executable": desktop_bin or clean_app}
                    )

        # Pattern 2: Targeted Web Search: "search <query> on/using <browser>"
        m_search_app = re.search(
            r'^(?:search\s+for|search|google)\s+(.+?)\s+(?:on|in|using)\s+(brave|chrome|edge|firefox|opera)$',
            lower
        )
        if m_search_app:
            q = m_search_app.group(1).strip()
            br = m_search_app.group(2).strip()
            encoded_q = urllib.parse.quote_plus(q)
            return ParsedIntent(
                domain="browser",
                action="search_on_browser",
                target=f"https://www.google.com/search?q={encoded_q}",
                target_app=br,
                parameters={"query": q, "browser": br, "executable": BROWSER_IDENTIFIERS.get(br, "chrome.exe")}
            )

        # Pattern 3: Standard Open ("open youtube", "open notepad") without specified app
        if not re.search(r'\b(?:then|and then|after that|and play|and search)\b', lower):
            m_std_open = re.match(r'^(?:open|launch|start)\s+([a-zA-Z0-9\.\-\s]+?)(?:\s+app)?$', lower)
            if m_std_open:
                ent = m_std_open.group(1).strip()
                # If entity is a web service or domain, it's a browser open on DEFAULT browser
                if ent in WEB_SERVICES:
                    return ParsedIntent(
                        domain="browser",
                        action="open_default_browser",
                        target=WEB_SERVICES[ent],
                        target_app=None,
                        parameters={"service": ent, "url": WEB_SERVICES[ent]}
                    )
                if any(ent.startswith(p) for p in ("http://", "https://", "www.")) or any(ent.endswith(ext) for ext in (".com", ".org", ".net")):
                    url = ent if ent.startswith("http") else f"https://{ent}"
                    return ParsedIntent(
                        domain="browser",
                        action="open_default_browser",
                        target=url,
                        target_app=None,
                        parameters={"url": url}
                    )
                # Otherwise, it's a native desktop app
                return ParsedIntent(
                    domain="app",
                    action="open_app",
                    target=ent,
                    target_app=None,
                    parameters={"app_name": ent}
                )

        return None

    def _parse_email(self, lower: str, raw: str) -> Optional[ParsedIntent]:
        # Send Email ("send email to john@example.com saying ...")
        m_send = re.search(
            r'send\s+(?:an?\s+)?email\s+to\s+([^\s]+?)(?:\s+(?:with\s+)?subject\s+[\'"]?([^\'"]+?)[\'"]?)?(?:\s+(?:saying|with\s+body|body)\s+(.+))?$',
            raw,
            re.IGNORECASE
        )
        if m_send:
            to_addr = m_send.group(1).strip()
            subj = m_send.group(2).strip() if m_send.group(2) else "No Subject"
            body = m_send.group(3).strip() if m_send.group(3) else ""
            return ParsedIntent(
                domain="email",
                action="send_email",
                target=to_addr,
                parameters={"to": to_addr, "subject": subj, "body": body}
            )

        # Check / Read Email ("check my emails", "read unread emails")
        if re.search(r'^(?:check|read|get|fetch)\s+(?:my\s+)?(?:unread\s+)?emails?$', lower):
            return ParsedIntent(domain="email", action="read_emails", target="inbox", parameters={"unread_only": True, "limit": 5})

        return None

    def _parse_document_mutation(self, lower: str, raw: str) -> Optional[ParsedIntent]:
        # Merge PDFs ("merge file1.pdf and file2.pdf into combined.pdf")
        m_merge = re.search(r'merge\s+(.+?)\s+into\s+(.+?\.pdf)$', lower)
        if m_merge:
            sources = [s.strip().strip("'\"") for s in re.split(r',|\band\b', m_merge.group(1)) if s.strip()]
            out_file = m_merge.group(2).strip().strip("'\"")
            return ParsedIntent(
                domain="document",
                action="merge_pdf",
                target=out_file,
                parameters={"input_paths": sources, "output_path": out_file}
            )

        # Append to Word document ("append summary to report.docx")
        m_append = re.search(r'append\s+(.+?)\s+to\s+(.+?\.(?:docx|doc|txt))$', raw, re.IGNORECASE)
        if m_append:
            content = m_append.group(1).strip()
            target_doc = m_append.group(2).strip()
            return ParsedIntent(
                domain="document",
                action="append_doc",
                target=target_doc,
                parameters={"content": content, "file_path": target_doc}
            )

        return None


# Global singleton intent parser
intent_parser = SemanticIntentParser()
