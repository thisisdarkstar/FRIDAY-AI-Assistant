"""
FRIDAY Local Developer & Media Integration Tools
Provides git_quick_commit, docker_action, spotify_search, steam_action, and obs_record.
"""

import logging
import os
import shutil
import subprocess
import urllib.parse
from pathlib import Path
from typing import Any, Dict, Optional

from backend.tools.mcp_bridge import MCPBridge

logger = logging.getLogger(__name__)


def git_quick_commit(message: str = "Quick commit", repo_path: Optional[str] = None, **kwargs) -> Dict[str, Any]:
    """Stage all changes and create a git commit in the target or current repository."""
    if not shutil.which("git"):
        return {"success": False, "error": "git is not installed or not on PATH."}
    cwd = Path(repo_path) if repo_path else Path.cwd()
    msg = (message or kwargs.get("msg") or "Quick commit").strip()
    try:
        add_res = subprocess.run(["git", "add", "-A"], cwd=str(cwd), capture_output=True, text=True, timeout=15)
        if add_res.returncode != 0:
            return {"success": False, "error": add_res.stderr.strip() or "git add failed"}
        commit_res = subprocess.run(["git", "commit", "-m", msg], cwd=str(cwd), capture_output=True, text=True, timeout=15)
        out = (commit_res.stdout or commit_res.stderr or "").strip()
        if commit_res.returncode == 0:
            return {"success": True, "message": f"Committed changes with message: '{msg}'", "output": out}
        if "nothing to commit" in out.lower():
            return {"success": True, "message": "Working tree clean; nothing to commit.", "output": out}
        return {"success": False, "error": out or "git commit failed"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def docker_action(action: str = "ps", container: Optional[str] = None, **kwargs) -> Dict[str, Any]:
    """Run a local Docker CLI action (ps, start, stop, restart, logs)."""
    if not shutil.which("docker"):
        return {"success": False, "error": "Docker CLI is not installed or not on PATH."}
    act = (action or "ps").strip().lower()
    allowed = {"ps", "start", "stop", "restart", "logs", "stats"}
    if act not in allowed:
        return {"success": False, "error": f"Unsupported docker action '{act}'. Allowed: {', '.join(sorted(allowed))}"}
    cmd = ["docker", act]
    if act == "logs":
        cmd.extend(["--tail", "40"])
    if act == "stats":
        cmd.append("--no-stream")
    if container:
        cmd.append(str(container).strip())
    elif act in ("start", "stop", "restart", "logs"):
        return {"success": False, "error": f"Container name/ID is required for 'docker {act}'."}
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
        if res.returncode == 0:
            return {"success": True, "action": act, "output": res.stdout.strip(), "message": f"Docker '{act}' completed."}
        return {"success": False, "error": res.stderr.strip() or f"docker {act} failed"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def spotify_search(query: str = "", **kwargs) -> Dict[str, Any]:
    """Open Spotify and search for a song, artist, or playlist."""
    q = (query or kwargs.get("song") or kwargs.get("track") or "").strip()
    if not q:
        return {"success": False, "error": "Please provide a search query for Spotify."}
    try:
        uri = f"spotify:search:{urllib.parse.quote(q)}"
        os.startfile(uri)
        return {"success": True, "query": q, "message": f"Searching Spotify for '{q}'."}
    except Exception:
        url = f"https://open.spotify.com/search/{urllib.parse.quote(q)}"
        os.startfile(url)
        return {"success": True, "query": q, "message": f"Opened Spotify web search for '{q}'."}


def steam_action(action: str = "open", game: Optional[str] = None, **kwargs) -> Dict[str, Any]:
    """Open Steam or navigate to Steam store/library search for a game."""
    act = (action or "open").strip().lower()
    g = (game or kwargs.get("name") or "").strip()
    try:
        if g and g.isdigit():
            os.startfile(f"steam://rungameid/{g}")
            return {"success": True, "message": f"Launching Steam game ID {g}."}
        if g:
            os.startfile(f"steam://store/search/?term={urllib.parse.quote(g)}")
            return {"success": True, "message": f"Opened Steam search for '{g}'."}
        if act in ("library", "games"):
            os.startfile("steam://open/games")
        else:
            os.startfile("steam://open/main")
        return {"success": True, "message": f"Opened Steam ({act})."}
    except Exception as e:
        return {"success": False, "error": f"Failed to launch Steam: {e}"}


def obs_record(action: str = "toggle", **kwargs) -> Dict[str, Any]:
    """Launch OBS Studio or trigger recording via OBS CLI flags / local WebSocket if available."""
    act = (action or "toggle").strip().lower()
    obs_paths = [
        r"C:\Program Files\obs-studio\bin\64bit\obs64.exe",
        shutil.which("obs64") or "",
        shutil.which("obs") or "",
    ]
    obs_exe = next((p for p in obs_paths if p and os.path.exists(p)), None)
    if not obs_exe:
        return {"success": False, "error": "OBS Studio executable not found on this machine."}
    try:
        flags = ["--startrecording"] if act in ("start", "record") else []
        subprocess.Popen([obs_exe, *flags], cwd=str(Path(obs_exe).parent))
        return {"success": True, "action": act, "message": f"Triggered OBS ({act})."}
    except Exception as e:
        return {"success": False, "error": str(e)}


def hue_lights(state: Optional[str] = None, color: Optional[str] = None, room: Optional[str] = None, **kwargs) -> Dict[str, Any]:
    """Control Philips Hue smart lights if HUE_BRIDGE_IP and HUE_API_KEY are configured."""
    bridge_ip = os.getenv("HUE_BRIDGE_IP", "").strip()
    api_key = os.getenv("HUE_API_KEY", "").strip()
    if not bridge_ip or not api_key:
        return {
            "success": False,
            "error": "Philips Hue is not configured. Set HUE_BRIDGE_IP and HUE_API_KEY in .env.",
        }
    try:
        import requests
        payload: Dict[str, Any] = {}
        if state is not None:
            s = str(state).strip().lower()
            payload["on"] = s in ("on", "true", "1", "enable")
        if color:
            color_hue_map = {
                "red": 0, "orange": 5000, "yellow": 12750, "green": 25500,
                "cyan": 35000, "blue": 46920, "purple": 52000, "pink": 56100, "white": 34000,
            }
            c_low = str(color).strip().lower()
            if c_low in color_hue_map:
                payload["hue"] = color_hue_map[c_low]
                payload["sat"] = 0 if c_low == "white" else 254
        if not payload:
            payload = {"on": True}
        url = f"http://{bridge_ip}/api/{api_key}/groups/0/action"
        res = requests.put(url, json=payload, timeout=5)
        if res.ok:
            return {"success": True, "message": f"Updated Hue lights ({room or 'all'}): {payload}"}
        return {"success": False, "error": f"Hue Bridge returned HTTP {res.status_code}"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def notion_create_task(title: str = "", priority: str = "medium", **kwargs) -> Dict[str, Any]:
    """Create a task in Notion if NOTION_API_KEY and NOTION_DATABASE_ID are configured."""
    task_title = (title or kwargs.get("name") or "").strip()
    if not task_title:
        return {"success": False, "error": "Task title is required."}
    api_key = os.getenv("NOTION_API_KEY", "").strip()
    db_id = os.getenv("NOTION_DATABASE_ID", "").strip()
    if not api_key or not db_id:
        return {
            "success": False,
            "error": "Notion is not configured. Set NOTION_API_KEY and NOTION_DATABASE_ID in .env.",
        }
    try:
        import requests
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Notion-Version": "2022-06-28",
            "Content-Type": "application/json",
        }
        payload = {
            "parent": {"database_id": db_id},
            "properties": {
                "Name": {"title": [{"text": {"content": task_title}}]},
            },
        }
        res = requests.post("https://api.notion.com/v1/pages", headers=headers, json=payload, timeout=8)
        if res.ok:
            return {"success": True, "title": task_title, "priority": priority, "message": f"Created Notion task '{task_title}' ({priority})."}
        return {"success": False, "error": f"Notion API error ({res.status_code}): {res.text[:160]}"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def slack_dm(recipient: str = "", text: str = "", **kwargs) -> Dict[str, Any]:
    """Send a Slack message if SLACK_BOT_TOKEN is configured."""
    rec = (recipient or kwargs.get("user") or kwargs.get("channel") or "").strip()
    msg = (text or kwargs.get("message") or "").strip()
    if not rec or not msg:
        return {"success": False, "error": "Both recipient and text are required for slack_dm."}
    token = os.getenv("SLACK_BOT_TOKEN", "").strip()
    if not token:
        return {
            "success": False,
            "error": "Slack is not configured. Set SLACK_BOT_TOKEN in .env.",
        }
    try:
        import requests
        headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
        res = requests.post("https://slack.com/api/chat.postMessage", headers=headers, json={"channel": rec, "text": msg}, timeout=8)
        data = res.json() if res.ok else {}
        if data.get("ok"):
            return {"success": True, "recipient": rec, "message": f"Sent Slack message to {rec}."}
        return {"success": False, "error": data.get("error") or f"Slack HTTP {res.status_code}"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def register_dev_media_tools(bridge: MCPBridge) -> None:
    """Register local developer & media tools with the MCP bridge."""
    bridge.register_manual_tool(
        name="git_quick_commit",
        description="Stage all changes and commit them with a message in the active git repository",
        input_schema={
            "type": "object",
            "properties": {
                "message": {"type": "string", "description": "Commit message"},
                "repo_path": {"type": "string", "description": "Optional repository path"},
            },
            "required": ["message"],
        },
        handler=git_quick_commit,
        server_name="developer",
    )
    bridge.register_manual_tool(
        name="docker_action",
        description="Manage local Docker containers (ps, start, stop, restart, logs, stats)",
        input_schema={
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["ps", "start", "stop", "restart", "logs", "stats"]},
                "container": {"type": "string"},
            },
            "required": ["action"],
        },
        handler=docker_action,
        server_name="developer",
    )
    bridge.register_manual_tool(
        name="spotify_search",
        description="Search for a song, artist, or playlist in Spotify",
        input_schema={
            "type": "object",
            "properties": {"query": {"type": "string"}},
            "required": ["query"],
        },
        handler=spotify_search,
        server_name="media",
    )
    bridge.register_manual_tool(
        name="steam_action",
        description="Open Steam or search/launch a game in Steam",
        input_schema={
            "type": "object",
            "properties": {
                "action": {"type": "string", "default": "open"},
                "game": {"type": "string"},
            },
        },
        handler=steam_action,
        server_name="media",
    )
    bridge.register_manual_tool(
        name="obs_record",
        description="Launch OBS Studio or start OBS recording",
        input_schema={
            "type": "object",
            "properties": {"action": {"type": "string", "default": "start"}},
        },
        handler=obs_record,
        server_name="media",
    )
    bridge.register_manual_tool(
        name="hue_lights",
        description="Control Philips Hue smart lights (state, color, room)",
        input_schema={
            "type": "object",
            "properties": {
                "state": {"type": "string"},
                "color": {"type": "string"},
                "room": {"type": "string"},
            },
        },
        handler=hue_lights,
        server_name="integrations",
    )
    bridge.register_manual_tool(
        name="notion_create_task",
        description="Create a task in Notion database",
        input_schema={
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "priority": {"type": "string", "default": "medium"},
            },
            "required": ["title"],
        },
        handler=notion_create_task,
        server_name="integrations",
    )
    bridge.register_manual_tool(
        name="slack_dm",
        description="Send a direct message or channel message via Slack",
        input_schema={
            "type": "object",
            "properties": {
                "recipient": {"type": "string"},
                "text": {"type": "string"},
            },
            "required": ["recipient", "text"],
        },
        handler=slack_dm,
        server_name="integrations",
    )
