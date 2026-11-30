"""
FRIDAY Project Workspace Manager
Discovers, opens, and creates coding workspaces inside D:\\Projects (or FRIDAY_PROJECTS_DIR)
and launches the user's code editor directly inside the project folder.
"""

import logging
import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional

from backend.tools.mcp_bridge import MCPBridge

logger = logging.getLogger(__name__)

PROJECTS_ROOT = Path(os.getenv("FRIDAY_PROJECTS_DIR", r"D:\Projects"))

EDITOR_ALIASES: Dict[str, List[str]] = {
    "code": [
        "code",
        "code.cmd",
        os.path.expandvars(r"%LOCALAPPDATA%\Programs\Microsoft VS Code\bin\code.cmd"),
        os.path.expandvars(r"%LOCALAPPDATA%\Programs\Microsoft VS Code\Code.exe"),
        r"C:\Program Files\Microsoft VS Code\bin\code.cmd",
        r"C:\Program Files\Microsoft VS Code\Code.exe",
    ],
    "cursor": [
        "cursor",
        "cursor.cmd",
        os.path.expandvars(r"%LOCALAPPDATA%\Programs\cursor\Cursor.exe"),
    ],
    "windsurf": [
        "windsurf",
        "windsurf.cmd",
        os.path.expandvars(r"%LOCALAPPDATA%\Programs\windsurf\Windsurf.exe"),
    ],
    "antigravity": [
        "antigravity",
        "agy",
        os.path.expandvars(r"%LOCALAPPDATA%\agy\bin\agy.EXE"),
    ],
    "zed": [
        "zed",
        os.path.expandvars(r"%LOCALAPPDATA%\Programs\Zed\bin\zed.EXE"),
    ],
}


def _normalize_slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())


def _resolve_editor_executable(editor: str = "code") -> Optional[str]:
    key = (editor or "code").strip().lower()
    if key in ("vscode", "vs code", "visual studio code"):
        key = "code"
    candidates = EDITOR_ALIASES.get(key, [key])
    for cand in candidates:
        if not cand:
            continue
        found = shutil.which(cand)
        if found:
            return found
        if os.path.exists(cand):
            return cand
    # Fallback to VS Code if requested editor wasn't found
    if key != "code":
        return _resolve_editor_executable("code")
    return None


def _launch_editor_in_folder(folder: Path, editor: str = "code") -> Dict[str, Any]:
    exe = _resolve_editor_executable(editor)
    if not exe:
        # Fallback: open folder in Windows Explorer
        try:
            os.startfile(str(folder))
            return {"launched": True, "editor": "explorer", "warning": f"Code editor '{editor}' not found on PATH; opened folder in Explorer."}
        except Exception as e:
            return {"launched": False, "error": str(e)}

    try:
        exe_low = exe.lower()
        if exe_low.endswith((".cmd", ".bat")):
            cmd = ["cmd", "/c", exe, "-n", str(folder)]
            flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        elif "zed" in exe_low:
            cmd = [exe, str(folder)]
            flags = 0
        else:
            cmd = [exe, "-n", str(folder)]
            flags = 0

        subprocess.Popen(cmd, cwd=str(folder), creationflags=flags)
        return {"launched": True, "editor": Path(exe).stem}
    except Exception as e:
        logger.error(f"Failed to launch editor '{exe}' in '{folder}': {e}")
        return {"launched": False, "error": str(e)}


def _list_project_dirs() -> List[Path]:
    if not PROJECTS_ROOT.exists() or not PROJECTS_ROOT.is_dir():
        return []
    return sorted(
        [p for p in PROJECTS_ROOT.iterdir() if p.is_dir() and not p.name.startswith(".")],
        key=lambda p: p.name.lower(),
    )


def _find_project_dir(query: str) -> Optional[Path]:
    dirs = _list_project_dirs()
    if not dirs or not query:
        return None

    q_raw = query.strip().lower()
    q_norm = _normalize_slug(query)
    q_tokens = [t for t in re.split(r"[\s\-_]+", q_raw) if t]

    # 1. Exact case-insensitive match
    for d in dirs:
        if d.name.lower() == q_raw:
            return d

    # 2. Exact normalized slug match (e.g. "desktop llm" -> "desktop-llm")
    for d in dirs:
        if _normalize_slug(d.name) == q_norm:
            return d

    # 3. Prefix or token-all-present match
    for d in dirs:
        name_low = d.name.lower()
        if name_low.startswith(q_raw) or (q_tokens and all(tok in name_low for tok in q_tokens)):
            return d

    # 4. Substring match on normalized slug
    for d in dirs:
        if q_norm and q_norm in _normalize_slug(d.name):
            return d

    return None


def open_project_workspace(
    project_name: str = "",
    editor: str = "code",
    arrange_layout: bool = False,
    create_if_missing: bool = False,
    **kwargs,
) -> Dict[str, Any]:
    """
    Search D:\\Projects (or FRIDAY_PROJECTS_DIR) for a project matching `project_name`
    and open the code editor directly inside that project folder.
    """
    name = (project_name or kwargs.get("name") or kwargs.get("workspace") or kwargs.get("project") or "").strip()
    if not name:
        return {"success": False, "error": "Please specify a project workspace name."}

    if not PROJECTS_ROOT.exists():
        return {
            "success": False,
            "error": f"Projects root directory '{PROJECTS_ROOT}' does not exist.",
        }

    match = _find_project_dir(name)
    if not match:
        if create_if_missing:
            return create_project_workspace(project_name=name, editor=editor)
        available = [d.name for d in _list_project_dirs()[:15]]
        return {
            "success": False,
            "not_found": True,
            "project_name": name,
            "projects_root": str(PROJECTS_ROOT),
            "available_projects": available,
            "message": f"No project matching '{name}' found in {PROJECTS_ROOT}. Say 'create workspace {name}' to create it.",
        }

    launch_res = _launch_editor_in_folder(match, editor=editor)
    if not launch_res.get("launched"):
        return {"success": False, "error": launch_res.get("error", "Failed to launch editor"), "path": str(match)}

    # Optionally apply saved layout profile or coding preset
    layout_note = ""
    try:
        from backend.memory.store import memory_store
        if memory_store.get_workspace_profile(match.name):
            from backend.tools.apps import load_workspace_profile
            load_workspace_profile(match.name)
            layout_note = " and restored saved layout"
        elif arrange_layout:
            from backend.tools.apps import arrange_workspace_preset
            arrange_workspace_preset("coding")
            layout_note = " with coding layout"
    except Exception as ex:
        logger.debug(f"Workspace layout note: {ex}")

    ed_name = launch_res.get("editor", editor)
    return {
        "success": True,
        "project": match.name,
        "path": str(match),
        "editor": ed_name,
        "message": f"Opened '{match.name}' in {ed_name}{layout_note}.",
    }


def create_project_workspace(
    project_name: str = "",
    editor: str = "code",
    init_git: bool = True,
    **kwargs,
) -> Dict[str, Any]:
    """
    Create a new project folder inside D:\\Projects (or FRIDAY_PROJECTS_DIR),
    initialize README.md & git (optional), and open the code editor in it.
    """
    raw = (project_name or kwargs.get("name") or kwargs.get("workspace") or kwargs.get("project") or "").strip()
    if not raw:
        return {"success": False, "error": "Please specify a name for the new workspace."}

    # Sanitize folder name safely (prevent path traversal)
    folder_name = re.sub(r'[<>:"/\\|?*]+', "-", raw).strip(" .")
    folder_name = re.sub(r"\s+", "-", folder_name)
    if not folder_name:
        return {"success": False, "error": f"Invalid workspace name: '{raw}'"}

    PROJECTS_ROOT.mkdir(parents=True, exist_ok=True)
    target = PROJECTS_ROOT / folder_name
    already_existed = target.exists()
    target.mkdir(parents=True, exist_ok=True)

    readme = target / "README.md"
    if not readme.exists():
        try:
            readme.write_text(f"# {raw}\n", encoding="utf-8")
        except Exception:
            pass

    git_initialized = False
    if init_git and not (target / ".git").exists() and shutil.which("git"):
        try:
            subprocess.run(["git", "init"], cwd=str(target), capture_output=True, timeout=8)
            git_initialized = True
        except Exception:
            pass

    launch_res = _launch_editor_in_folder(target, editor=editor)
    ed_name = launch_res.get("editor", editor)

    verb = "Opened existing" if already_existed else "Created"
    return {
        "success": bool(launch_res.get("launched")),
        "created": not already_existed,
        "project": target.name,
        "path": str(target),
        "editor": ed_name,
        "git_initialized": git_initialized,
        "message": f"{verb} workspace '{target.name}' in {PROJECTS_ROOT} and opened it in {ed_name}.",
    }


def list_project_workspaces() -> Dict[str, Any]:
    """List all project folders inside D:\\Projects along with saved layout presets."""
    dirs = [d.name for d in _list_project_dirs()]
    return {
        "success": True,
        "projects_root": str(PROJECTS_ROOT),
        "count": len(dirs),
        "projects": dirs,
        "message": f"Found {len(dirs)} project(s) in {PROJECTS_ROOT}: {', '.join(dirs[:10])}" + ("..." if len(dirs) > 10 else ""),
    }


def register_workspace_tools(bridge: MCPBridge) -> None:
    """Register project workspace discovery, creation, and editor-launch tools."""
    bridge.register_manual_tool(
        name="open_project_workspace",
        description="Search D:\\Projects for a project folder by name and open it in the code editor",
        input_schema={
            "type": "object",
            "properties": {
                "project_name": {"type": "string", "description": "Project folder name or search keyword"},
                "editor": {"type": "string", "default": "code", "description": "Editor to open: code, cursor, windsurf, antigravity"},
                "arrange_layout": {"type": "boolean", "default": False},
                "create_if_missing": {"type": "boolean", "default": False},
            },
            "required": ["project_name"],
        },
        handler=open_project_workspace,
        server_name="workspace",
    )
    bridge.register_manual_tool(
        name="create_project_workspace",
        description="Create a new project folder inside D:\\Projects and open the code editor inside it",
        input_schema={
            "type": "object",
            "properties": {
                "project_name": {"type": "string", "description": "Name of the new project folder to create"},
                "editor": {"type": "string", "default": "code"},
                "init_git": {"type": "boolean", "default": True},
            },
            "required": ["project_name"],
        },
        handler=create_project_workspace,
        server_name="workspace",
    )
    bridge.register_manual_tool(
        name="list_project_workspaces",
        description="List all available project folders inside D:\\Projects",
        input_schema={"type": "object", "properties": {}},
        handler=list_project_workspaces,
        server_name="workspace",
    )
