"""
File Operations Tools - Read, write, delete, list files

Safety: all public functions validate paths against a strict whitelist of
user-owned directories. System paths and dangerous file extensions are blocked.
"""

import os
import logging
import shutil
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Safe-path configuration
# ---------------------------------------------------------------------------

def _safe_roots() -> list[Path]:
    """Resolved absolute paths the agent is allowed to access."""
    home = Path.home()
    roots = [
        home / "Downloads",
        home / "Documents",
        home / "Desktop",
        home / "Pictures",
        home / "Music",
        home / "Videos",
    ]
    # Project-local data directory (always allowed for FRIDAY's own files)
    project_data = Path(__file__).resolve().parent.parent / "data"
    roots.append(project_data)
    return [r.resolve() for r in roots]


# Fragments that must NOT appear in a resolved path (case-insensitive).
_BLOCKED_SEGMENTS = (
    os.sep + "windows" + os.sep,
    os.sep + "system32" + os.sep,
    os.sep + "syswow64" + os.sep,
    os.sep + "drivers" + os.sep,
    os.sep + "boot" + os.sep,
    os.sep + "recovery" + os.sep,
    os.sep + "efi" + os.sep,
    os.sep + "program files" + os.sep,
    os.sep + "program files (x86)" + os.sep,
    os.sep + "programdata" + os.sep,
    os.sep + "appdata" + os.sep + "roaming" + os.sep,
    os.sep + "appdata" + os.sep + "local" + os.sep + "microsoft" + os.sep,
    os.sep + "appdata" + os.sep + "local" + os.sep + "temp" + os.sep,
)

# Extensions blocked for read and write (execution-capable or sensitive).
_BLOCKED_EXTENSIONS = frozenset({
    ".exe", ".dll", ".sys", ".bat", ".cmd", ".reg", ".msi", ".ps1",
    ".vbs", ".wsf", ".inf", ".scr", ".pif", ".com", ".cpl", ".lnk",
    ".jar", ".hta", ".jse", ".vbe",
})


def _validate_path(
    raw: str,
    *,
    check_extension: bool = False,
    must_exist: bool = False,
) -> tuple[bool, str, Optional[Path]]:
    """
    Validate that *raw* is a safe path for FRIDAY to touch.

    Returns (ok, reason, resolved_path).
    If ok is False, reason explains why; resolved_path is None.
    """
    if not raw or not raw.strip():
        return False, "Empty path.", None

    try:
        resolved = Path(raw).expanduser().resolve()
    except Exception as exc:
        return False, f"Cannot resolve path: {exc}", None

    if must_exist and not resolved.exists():
        return False, f"Path does not exist: {resolved}", None

    # Blocked-segment check (catches system dirs even when not in whitelist).
    resolved_lower = os.sep + str(resolved).lower() + os.sep
    for segment in _BLOCKED_SEGMENTS:
        if segment in resolved_lower:
            return False, f"Access to system directory is not allowed.", None

    # Whitelist check - must be inside at least one safe root.
    safe_roots = _safe_roots()
    in_safe_root = any(
        resolved == root or resolved.is_relative_to(root)
        for root in safe_roots
    )
    if not in_safe_root:
        allowed = ", ".join(str(r) for r in safe_roots)
        return False, (
            f"Path is outside allowed directories. "
            f"Allowed: {allowed}"
        ), None

    # Extension check for read/write operations.
    if check_extension and resolved.suffix.lower() in _BLOCKED_EXTENSIONS:
        return False, f"File type '{resolved.suffix}' is not allowed.", None

    return True, "", resolved


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

DEFAULT_DOWNLOADS = str(Path.home() / "Downloads")


def read_file(file_path: str, encoding: str = "utf-8") -> dict:
    """Read a file from a user-safe directory."""
    ok, reason, resolved = _validate_path(
        file_path, check_extension=True, must_exist=True
    )
    if not ok:
        return {"success": False, "error": reason}
    try:
        content = resolved.read_text(encoding=encoding)
        return {"success": True, "content": content, "path": str(resolved)}
    except Exception as e:
        return {"success": False, "error": str(e)}


def write_file(file_path: str, content: str, encoding: str = "utf-8") -> dict:
    """Write content to a file in a user-safe directory."""
    ok, reason, resolved = _validate_path(file_path, check_extension=True)
    if not ok:
        return {"success": False, "error": reason}
    # Parent directory must also be safe.
    ok2, reason2, _ = _validate_path(str(resolved.parent), check_extension=False)
    if not ok2:
        return {"success": False, "error": reason2}
    try:
        resolved.parent.mkdir(parents=True, exist_ok=True)
        resolved.write_text(content, encoding=encoding)
        return {"success": True, "path": str(resolved)}
    except Exception as e:
        return {"success": False, "error": str(e)}


def _truthy(value) -> bool:
    if isinstance(value, bool):
        return value
    if value is None:
        return False
    return str(value).strip().lower() in {"1", "true", "yes", "y", "on"}


def preview_delete_file(file_path: str) -> dict:
    """Return a non-destructive preview for a file or directory deletion."""
    ok, reason, resolved = _validate_path(
        file_path, check_extension=False, must_exist=True
    )
    if not ok:
        return {"success": False, "error": reason}

    try:
        if resolved.is_dir():
            direct_children = list(resolved.iterdir())
            sample_children = [child.name for child in direct_children[:5]]
            total_entries = sum(1 for _ in resolved.rglob("*"))
            return {
                "success": True,
                "path": str(resolved),
                "name": resolved.name,
                "is_dir": True,
                "child_count": len(direct_children),
                "total_entries": total_entries,
                "sample_children": sample_children,
            }

        stat = resolved.stat()
        return {
            "success": True,
            "path": str(resolved),
            "name": resolved.name,
            "is_dir": False,
            "size": stat.st_size,
        }
    except Exception as exc:
        return {"success": False, "error": str(exc)}


def delete_file(file_path: str, recursive: bool = False) -> dict:
    """Delete a file, or delete a directory only when recursive=True."""
    ok, reason, resolved = _validate_path(
        file_path, check_extension=False, must_exist=True
    )
    if not ok:
        return {"success": False, "error": reason}
    try:
        if resolved.is_dir():
            child_count = sum(1 for _ in resolved.iterdir())
            if not _truthy(recursive):
                return {
                    "success": False,
                    "error": (
                        "Directory deletion requires recursive=true. "
                        f"Refusing to delete folder with {child_count} item(s): {resolved}"
                    ),
                    "path": str(resolved),
                    "is_dir": True,
                    "child_count": child_count,
                    "requires_recursive": True,
                }
            total_entries = sum(1 for _ in resolved.rglob("*"))
            shutil.rmtree(resolved)
            return {
                "success": True,
                "path": str(resolved),
                "is_dir": True,
                "deleted_entries": total_entries,
            }
        else:
            resolved.unlink()
        return {"success": True, "path": str(resolved), "is_dir": False}
    except Exception as e:
        return {"success": False, "error": str(e)}


def list_directory(dir_path: str = None) -> dict:
    """List contents of a user-safe directory."""
    target = dir_path or DEFAULT_DOWNLOADS
    ok, reason, resolved = _validate_path(
        target, check_extension=False, must_exist=True
    )
    if not ok:
        return {"success": False, "error": reason}
    try:
        items = []
        for item in resolved.iterdir():
            items.append({
                "name": item.name,
                "is_dir": item.is_dir(),
                "size": item.stat().st_size if item.is_file() else 0,
            })
        return {"success": True, "path": str(resolved), "items": items}
    except Exception as e:
        return {"success": False, "error": str(e)}


def create_directory(dir_path: str) -> dict:
    """Create a directory inside a user-safe parent."""
    ok, reason, resolved = _validate_path(dir_path, check_extension=False)
    if not ok:
        return {"success": False, "error": reason}
    try:
        resolved.mkdir(parents=True, exist_ok=True)
        return {"success": True, "path": str(resolved)}
    except Exception as e:
        return {"success": False, "error": str(e)}


def file_exists(file_path: str) -> dict:
    """Check whether a file exists in a user-safe directory."""
    ok, reason, resolved = _validate_path(file_path, check_extension=False)
    if not ok:
        return {"success": False, "error": reason, "exists": False}
    return {"success": True, "exists": resolved.exists(), "path": str(resolved)}


def get_file_info(file_path: str) -> dict:
    """Get metadata for a file in a user-safe directory."""
    ok, reason, resolved = _validate_path(
        file_path, check_extension=False, must_exist=True
    )
    if not ok:
        return {"success": False, "error": reason}
    try:
        stat = resolved.stat()
        return {
            "success": True,
            "path": str(resolved),
            "name": resolved.name,
            "size": stat.st_size,
            "is_dir": resolved.is_dir(),
            "modified": stat.st_mtime,
        }
    except Exception as e:
        return {"success": False, "error": str(e)}
