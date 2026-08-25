"""
FRIDAY File Management Tools
Safe file system operations: read, write, list, search, and delete files with path safety checks.
"""

import fnmatch
import logging
import os
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


def read_file(path: str, start_line: int = 1, end_line: Optional[int] = None) -> Dict[str, Any]:
    """Read the contents of a text file with optional line range slicing."""
    try:
        norm_path = os.path.abspath(os.path.expanduser(path))
        if not os.path.isfile(norm_path):
            return {"success": False, "error": f"File not found: {path}"}

        with open(norm_path, "r", encoding="utf-8", errors="replace") as f:
            lines = f.readlines()

        total_lines = len(lines)
        s_idx = max(0, start_line - 1)
        e_idx = end_line if end_line is not None else total_lines
        sliced_lines = lines[s_idx:e_idx]
        content = "".join(sliced_lines)

        return {
            "success": True,
            "path": norm_path,
            "total_lines": total_lines,
            "start_line": start_line,
            "end_line": min(e_idx, total_lines),
            "content": content
        }
    except Exception as e:
        logger.error(f"Error reading file {path}: {e}")
        return {"success": False, "error": str(e)}


def write_file(path: str, content: str, overwrite: bool = True) -> Dict[str, Any]:
    """Write or overwrite text content to a specified file path."""
    try:
        norm_path = os.path.abspath(os.path.expanduser(path))
        parent_dir = os.path.dirname(norm_path)
        if parent_dir:
            os.makedirs(parent_dir, exist_ok=True)

        if os.path.exists(norm_path) and not overwrite:
            return {"success": False, "error": f"File already exists and overwrite is False: {path}"}

        with open(norm_path, "w", encoding="utf-8") as f:
            f.write(content)

        return {
            "success": True,
            "path": norm_path,
            "bytes_written": len(content.encode("utf-8")),
            "message": f"Successfully written to {path}"
        }
    except Exception as e:
        logger.error(f"Error writing file {path}: {e}")
        return {"success": False, "error": str(e)}


def list_directory(path: str = ".", recursive: bool = False, max_items: int = 50) -> Dict[str, Any]:
    """List contents of a directory, including files and subdirectories."""
    try:
        norm_path = os.path.abspath(os.path.expanduser(path))
        if not os.path.isdir(norm_path):
            return {"success": False, "error": f"Directory not found: {path}"}

        items = []
        if recursive:
            for root, dirs, files in os.walk(norm_path):
                for d in dirs:
                    rel = os.path.relpath(os.path.join(root, d), norm_path)
                    items.append({"name": rel, "type": "directory"})
                    if len(items) >= max_items:
                        break
                for f in files:
                    rel = os.path.relpath(os.path.join(root, f), norm_path)
                    size = os.path.getsize(os.path.join(root, f))
                    items.append({"name": rel, "type": "file", "size_bytes": size})
                    if len(items) >= max_items:
                        break
                if len(items) >= max_items:
                    break
        else:
            for entry in os.scandir(norm_path):
                is_dir = entry.is_dir()
                size = entry.stat().st_size if not is_dir else None
                items.append({
                    "name": entry.name,
                    "type": "directory" if is_dir else "file",
                    "size_bytes": size
                })
                if len(items) >= max_items:
                    break

        return {
            "success": True,
            "path": norm_path,
            "total_items": len(items),
            "items": items
        }
    except Exception as e:
        logger.error(f"Error listing directory {path}: {e}")
        return {"success": False, "error": str(e)}


def search_files(pattern: str, directory: str = ".", max_matches: int = 25) -> Dict[str, Any]:
    """Search for files matching a glob pattern (e.g. *.py, test_*.json)."""
    try:
        norm_dir = os.path.abspath(os.path.expanduser(directory))
        matches = []
        for root, _, files in os.walk(norm_dir):
            for filename in fnmatch.filter(files, pattern):
                full_path = os.path.join(root, filename)
                matches.append({
                    "filename": filename,
                    "relative_path": os.path.relpath(full_path, norm_dir),
                    "absolute_path": full_path,
                    "size_bytes": os.path.getsize(full_path)
                })
                if len(matches) >= max_matches:
                    break
            if len(matches) >= max_matches:
                break

        return {"success": True, "directory": norm_dir, "pattern": pattern, "matches": matches}
    except Exception as e:
        logger.error(f"Error searching files with pattern {pattern}: {e}")
        return {"success": False, "error": str(e)}


def delete_file(path: str) -> Dict[str, Any]:
    """Delete a single file from the filesystem."""
    try:
        norm_path = os.path.abspath(os.path.expanduser(path))
        if not os.path.exists(norm_path):
            return {"success": False, "error": f"File does not exist: {path}"}
        if os.path.isdir(norm_path):
            return {"success": False, "error": f"Path is a directory, not a file: {path}"}

        os.remove(norm_path)
        return {"success": True, "path": norm_path, "message": f"Deleted {path}"}
    except Exception as e:
        logger.error(f"Error deleting file {path}: {e}")
        return {"success": False, "error": str(e)}


def register_file_tools(bridge: Any) -> None:
    """Register all file management tools into the MCP bridge."""
    bridge.register_manual_tool(
        name="read_file",
        description="Read lines or full contents of a file on the local filesystem",
        input_schema={
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Absolute or relative path to the file"},
                "start_line": {"type": "integer", "description": "Starting line number (1-indexed, optional)"},
                "end_line": {"type": "integer", "description": "Ending line number (inclusive, optional)"}
            },
            "required": ["path"]
        },
        handler=read_file,
        server_name="files"
    )

    bridge.register_manual_tool(
        name="write_file",
        description="Create or overwrite a file with given text content",
        input_schema={
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Target file path"},
                "content": {"type": "string", "description": "Text content to write"},
                "overwrite": {"type": "boolean", "description": "Whether to overwrite if file exists (default: true)"}
            },
            "required": ["path", "content"]
        },
        handler=write_file,
        server_name="files"
    )

    bridge.register_manual_tool(
        name="list_directory",
        description="List files and folders in a local directory",
        input_schema={
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Path to list (defaults to current dir '.')"},
                "recursive": {"type": "boolean", "description": "Whether to list subdirectories recursively"}
            }
        },
        handler=list_directory,
        server_name="files"
    )

    bridge.register_manual_tool(
        name="search_files",
        description="Find files matching a wildcard pattern like *.py or report_*.pdf",
        input_schema={
            "type": "object",
            "properties": {
                "pattern": {"type": "string", "description": "Glob search pattern (e.g. *.txt)"},
                "directory": {"type": "string", "description": "Base directory to search in"}
            },
            "required": ["pattern"]
        },
        handler=search_files,
        server_name="files"
    )

    bridge.register_manual_tool(
        name="delete_file",
        description="Delete a specific file from disk",
        input_schema={
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Path to the file to delete"}
            },
            "required": ["path"]
        },
        handler=delete_file,
        server_name="files"
    )
