"""
FRIDAY Windows Native Probe Manager.
Maintains a persistent, long-lived PowerShell sidecar process communicating over JSON-lines
for sub-20ms foreground window detection, UIAutomation control tree inspection, and click/key tracking.
"""

import asyncio
import json
import logging
import os
import subprocess
import threading
import time
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

PROBE_SCRIPT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "probe.ps1")


class WindowsProbe:
    """Persistent Windows UI Automation probe sidecar manager."""

    _instance = None
    _lock = threading.Lock()

    @classmethod
    def get_instance(cls) -> "WindowsProbe":
        with cls._lock:
            if cls._instance is None:
                cls._instance = WindowsProbe()
            return cls._instance

    def __init__(self):
        self._process: Optional[subprocess.Popen] = None
        self._req_id = 0
        self._io_lock = threading.Lock()
        self._ready_event = threading.Event()
        self._last_ping = 0.0
        self._is_running = False

    def _ensure_process(self) -> bool:
        """Ensure the PowerShell probe sidecar is running and responsive."""
        if self._process is not None and self._process.poll() is None:
            return True

        if not os.path.exists(PROBE_SCRIPT_PATH):
            logger.warning(f"[WindowsProbe] Probe script not found at {PROBE_SCRIPT_PATH}")
            return False

        try:
            logger.info("[WindowsProbe] Spawning persistent Windows probe sidecar...")
            flags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0
            self._process = subprocess.Popen(
                ["powershell.exe", "-NoProfile", "-WindowStyle", "Hidden", "-ExecutionPolicy", "Bypass", "-File", PROBE_SCRIPT_PATH],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                bufsize=1,
                creationflags=flags,
            )
            # Read initial 'ready' handshake
            ready_line = self._process.stdout.readline()
            if ready_line:
                data = json.loads(ready_line)
                if data.get("ev") == "ready":
                    logger.info(f"[WindowsProbe] Probe sidecar online (PID: {data.get('pid')})")
                    self._is_running = True
                    return True
            logger.error("[WindowsProbe] Did not receive ready event from probe")
            return False
        except Exception as e:
            logger.error(f"[WindowsProbe] Failed to spawn probe sidecar: {e}")
            self._process = None
            return False

    def send_command(self, op: str, params: Optional[Dict[str, Any]] = None, timeout: float = 3.0) -> Dict[str, Any]:
        """Send a JSON-line command to the persistent probe and read the response."""
        with self._io_lock:
            if not self._ensure_process():
                return {"ok": False, "error": "Probe sidecar unavailable"}

            self._req_id += 1
            current_id = self._req_id

            payload = {"id": current_id, "op": op}
            if params:
                payload.update(params)

            try:
                msg = json.dumps(payload) + "\n"
                self._process.stdin.write(msg)
                self._process.stdin.flush()

                # Read lines until matching id or error
                start_t = time.time()
                while time.time() - start_t < timeout:
                    line = self._process.stdout.readline()
                    if not line:
                        break
                    line_str = line.strip()
                    if not line_str:
                        continue
                    try:
                        res = json.loads(line_str)
                        if res.get("id") == current_id:
                            return res
                    except Exception:
                        continue

                return {"ok": False, "error": "Probe response timed out"}
            except Exception as e:
                logger.error(f"[WindowsProbe] Error communicating with probe: {e}")
                self.terminate()
                return {"ok": False, "error": str(e)}

    def get_foreground(self, ignore_pid: Optional[int] = None) -> Dict[str, Any]:
        """Get foreground window title, PID, process name, and screen bounding box."""
        params = {}
        if ignore_pid:
            params["ignore"] = ignore_pid
        return self.send_command("fg", params)

    def list_controls(self, hwnd: Optional[int] = None, max_controls: int = 120, budget_ms: int = 800) -> Dict[str, Any]:
        """Extract interactive UI controls from the active window with bounding boxes."""
        params = {"max": max_controls, "budgetMs": budget_ms}
        if hwnd:
            params["hwnd"] = hwnd
        return self.send_command("uia.list", params, timeout=budget_ms / 1000.0 + 1.5)

    def find_control(self, name: str, control_type: Optional[str] = None, hwnd: Optional[int] = None) -> Dict[str, Any]:
        """Find the best matching control by name and type in the active window."""
        params = {"name": name}
        if control_type:
            params["type"] = control_type
        if hwnd:
            params["hwnd"] = hwnd
        return self.send_command("uia.find", params, timeout=2.0)

    def control_from_point(self, x: int, y: int, ignore_pid: Optional[int] = None) -> Dict[str, Any]:
        """Hit test control under given screen coordinates."""
        params = {"x": x, "y": y}
        if ignore_pid:
            params["ignorePid"] = ignore_pid
        return self.send_command("uia.frompoint", params)

    def get_cursor_pos(self) -> Dict[str, Any]:
        """Get physical cursor coordinates."""
        return self.send_command("cursor")

    def terminate(self):
        """Shut down the PowerShell probe sidecar."""
        with self._io_lock:
            if self._process:
                try:
                    self._process.terminate()
                except Exception:
                    pass
                self._process = None
                self._is_running = False


# Global singleton instance
windows_probe = WindowsProbe.get_instance()
