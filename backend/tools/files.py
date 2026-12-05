"""
FRIDAY File Management Tools
Safe file system operations: read, write, list, search, delete, move, copy, rename, zip/unzip archives,
grep across files, and reveal files in Windows Explorer.
"""

import fnmatch
import logging
import mimetypes
import os
import re
import shutil
import time
import urllib.parse
import zipfile
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
import httpx

logger = logging.getLogger(__name__)


# --- Basic Read, Write & List ---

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


def write_file(path: str, content: str, overwrite: bool = False, confirmed: bool = False, **kwargs) -> Dict[str, Any]:
    """Write or overwrite text content to a specified file path."""
    try:
        norm_path = os.path.abspath(os.path.expanduser(path))
        parent_dir = os.path.dirname(norm_path)
        if parent_dir:
            os.makedirs(parent_dir, exist_ok=True)

        if os.path.exists(norm_path) and not overwrite and not confirmed:
            return {"success": False, "verified": False, "error": f"File already exists and overwrite is False: {path}"}

        with open(norm_path, "w", encoding="utf-8") as f:
            f.write(content)

        return {
            "success": True,
            "verified": True,
            "path": norm_path,
            "bytes_written": len(content.encode("utf-8")),
            "message": f"Successfully written to {path}"
        }
    except Exception as e:
        logger.error(f"Error writing file {path}: {e}")
        return {"success": False, "verified": False, "error": str(e)}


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


def delete_file(path: str, confirmed: bool = False) -> Dict[str, Any]:
    """Delete a single file from the filesystem. Requires confirmed=True to prevent accidental deletion."""
    norm_path = os.path.abspath(os.path.expanduser(path))
    if not confirmed:
        return {
            "success": False,
            "requires_confirmation": True,
            "action": "delete_file",
            "path": norm_path,
            "message": f"CRITICAL ACTION: Deleting '{norm_path}' requires explicit user confirmation. Ask the user: 'Are you sure you want to permanently delete {os.path.basename(norm_path)}?' and only execute with confirmed=True when the user agrees."
        }

    try:
        if not os.path.exists(norm_path):
            return {"success": False, "error": f"File does not exist: {path}"}
        if os.path.isdir(norm_path):
            return {"success": False, "error": f"Path is a directory, not a file: {path}"}

        os.remove(norm_path)
        return {"success": True, "path": norm_path, "message": f"Deleted file {path}"}
    except Exception as e:
        logger.error(f"Error deleting file {path}: {e}")
        return {"success": False, "error": str(e)}


# --- Move, Copy & Rename ---

def move_file(source_path: str, destination_path: str) -> Dict[str, Any]:
    """Move a file or directory to a new location."""
    try:
        src = os.path.abspath(os.path.expanduser(source_path))
        dst = os.path.abspath(os.path.expanduser(destination_path))

        if not os.path.exists(src):
            return {"success": False, "error": f"Source path does not exist: {source_path}"}

        # If destination is directory, move inside
        if os.path.isdir(dst):
            dst = os.path.join(dst, os.path.basename(src))

        shutil.move(src, dst)
        from backend.core.undo import push_undo
        push_undo(f"move '{os.path.basename(src)}'", lambda s=dst, d=src: shutil.move(s, d))
        return {"success": True, "source": src, "destination": dst, "message": f"Moved '{source_path}' to '{destination_path}'"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def rename_file(source_path: str, new_name: str) -> Dict[str, Any]:
    """Rename a file or folder in place."""
    try:
        src = os.path.abspath(os.path.expanduser(source_path))
        if not os.path.exists(src):
            return {"success": False, "error": f"Path does not exist: {source_path}"}

        parent_dir = os.path.dirname(src)
        dst = os.path.join(parent_dir, new_name.strip())
        os.rename(src, dst)
        from backend.core.undo import push_undo
        push_undo(f"rename '{os.path.basename(src)}' to '{new_name.strip()}'", lambda s=dst, d=src: os.rename(s, d))
        return {"success": True, "old_path": src, "new_path": dst, "message": f"Renamed to '{new_name}'"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def copy_file(source_path: str, destination_path: str) -> Dict[str, Any]:
    """Copy a single file to a destination file path or directory."""
    try:
        src = os.path.abspath(os.path.expanduser(source_path))
        dst = os.path.abspath(os.path.expanduser(destination_path))

        if not os.path.isfile(src):
            return {"success": False, "error": f"Source file does not exist: {source_path}"}

        parent_dir = os.path.dirname(dst) if not os.path.isdir(dst) else dst
        if parent_dir:
            os.makedirs(parent_dir, exist_ok=True)

        res = shutil.copy2(src, dst)
        return {"success": True, "source": src, "destination": res, "message": f"Copied '{source_path}' to '{destination_path}'"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def copy_directory(source_path: str, destination_path: str) -> Dict[str, Any]:
    """Recursively copy an entire directory structure."""
    try:
        src = os.path.abspath(os.path.expanduser(source_path))
        dst = os.path.abspath(os.path.expanduser(destination_path))

        if not os.path.isdir(src):
            return {"success": False, "error": f"Source directory does not exist: {source_path}"}

        shutil.copytree(src, dst, dirs_exist_ok=True)
        return {"success": True, "source": src, "destination": dst, "message": f"Copied directory '{source_path}' to '{destination_path}'"}
    except Exception as e:
        return {"success": False, "error": str(e)}


# --- Directory Creation & Deletion ---

def create_directory(path: str) -> Dict[str, Any]:
    """Create a new directory and any necessary parent directories."""
    try:
        norm_path = os.path.abspath(os.path.expanduser(path))
        os.makedirs(norm_path, exist_ok=True)
        return {"success": True, "path": norm_path, "message": f"Created directory: {path}"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def delete_directory(path: str, recursive: bool = True, confirmed: bool = False) -> Dict[str, Any]:
    """Delete a directory. Requires confirmed=True to prevent accidental data loss."""
    norm_path = os.path.abspath(os.path.expanduser(path))
    if not confirmed:
        return {
            "success": False,
            "requires_confirmation": True,
            "action": "delete_directory",
            "path": norm_path,
            "message": f"CRITICAL ACTION: Deleting directory '{norm_path}' requires explicit user confirmation. Ask the user: 'Are you sure you want to delete directory {os.path.basename(norm_path)}?' and only proceed with confirmed=True when confirmed."
        }

    try:
        if not os.path.exists(norm_path):
            return {"success": False, "error": f"Directory does not exist: {path}"}
        if not os.path.isdir(norm_path):
            return {"success": False, "error": f"Path is not a directory: {path}"}

        if recursive:
            shutil.rmtree(norm_path)
        else:
            os.rmdir(norm_path)

        return {"success": True, "path": norm_path, "message": f"Deleted directory: {path}"}
    except Exception as e:
        return {"success": False, "error": str(e)}


# --- Metadata & Windows Explorer ---

def get_file_info(path: str) -> Dict[str, Any]:
    """Retrieve detailed file metadata, size, timestamps, and mime type."""
    try:
        norm_path = os.path.abspath(os.path.expanduser(path))
        if not os.path.exists(norm_path):
            return {"success": False, "error": f"Path does not exist: {path}"}

        stat = os.stat(norm_path)
        is_dir = os.path.isdir(norm_path)
        mime, _ = mimetypes.guess_type(norm_path)

        return {
            "success": True,
            "path": norm_path,
            "name": os.path.basename(norm_path),
            "is_directory": is_dir,
            "size_bytes": stat.st_size if not is_dir else None,
            "created_at": datetime.fromtimestamp(stat.st_ctime, tz=timezone.utc).isoformat(),
            "modified_at": datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc).isoformat(),
            "mime_type": mime or ("directory" if is_dir else "unknown"),
            "extension": os.path.splitext(norm_path)[1]
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def open_in_explorer(path: str) -> Dict[str, Any]:
    """Reveal and highlight a file or folder in Windows Explorer."""
    try:
        norm_path = os.path.abspath(os.path.expanduser(path))
        if not os.path.exists(norm_path):
            return {"success": False, "error": f"Path does not exist: {path}"}

        if os.path.isdir(norm_path):
            os.startfile(norm_path)
        else:
            import subprocess
            subprocess.Popen(f'explorer.exe /select,"{norm_path}"')

        return {"success": True, "message": f"Opened '{norm_path}' in Windows Explorer"}
    except Exception as e:
        return {"success": False, "error": str(e)}


# --- Zip Archiving & Extraction ---

def create_archive(source_path: str, output_zip_path: Optional[str] = None) -> Dict[str, Any]:
    """Compress a file or folder into a standard .zip archive."""
    try:
        src = os.path.abspath(os.path.expanduser(source_path))
        if not os.path.exists(src):
            return {"success": False, "error": f"Source path does not exist: {source_path}"}

        if not output_zip_path:
            output_zip_path = f"{src}.zip"
        else:
            output_zip_path = os.path.abspath(os.path.expanduser(output_zip_path))
            if not output_zip_path.endswith(".zip"):
                output_zip_path += ".zip"

        with zipfile.ZipFile(output_zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            if os.path.isfile(src):
                zf.write(src, os.path.basename(src))
            else:
                for root, _, files in os.walk(src):
                    for f in files:
                        full_p = os.path.join(root, f)
                        rel_p = os.path.relpath(full_p, src)
                        zf.write(full_p, rel_p)

        zip_size = os.path.getsize(output_zip_path)
        return {
            "success": True,
            "archive_path": output_zip_path,
            "size_bytes": zip_size,
            "message": f"Created zip archive '{output_zip_path}' ({zip_size:,} bytes)"
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def extract_archive(zip_path: str, extract_to_dir: Optional[str] = None) -> Dict[str, Any]:
    """Extract a .zip archive to a target directory."""
    try:
        z_path = os.path.abspath(os.path.expanduser(zip_path))
        if not os.path.isfile(z_path):
            return {"success": False, "error": f"Zip file does not exist: {zip_path}"}

        if not extract_to_dir:
            extract_to_dir = os.path.splitext(z_path)[0]

        dest_dir = os.path.abspath(os.path.expanduser(extract_to_dir))
        os.makedirs(dest_dir, exist_ok=True)

        with zipfile.ZipFile(z_path, "r") as zf:
            zf.extractall(dest_dir)
            namelist = zf.namelist()

        return {
            "success": True,
            "extracted_to": dest_dir,
            "files_count": len(namelist),
            "message": f"Extracted {len(namelist)} file(s) to '{dest_dir}'"
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


# --- Multi-File Grep / Text Search ---

def grep_files(query: str, directory: str = ".", file_pattern: str = "*", max_matches: int = 30) -> Dict[str, Any]:
    """Search for text or regex patterns across files in a directory."""
    try:
        norm_dir = os.path.abspath(os.path.expanduser(directory))
        regex = re.compile(query, re.IGNORECASE)
        results = []

        for root, _, files in os.walk(norm_dir):
            for filename in fnmatch.filter(files, file_pattern):
                # Skip binary / huge files
                if filename.endswith((".png", ".jpg", ".exe", ".dll", ".zip", ".pyc", ".mp4", ".bin")):
                    continue

                full_path = os.path.join(root, filename)
                try:
                    with open(full_path, "r", encoding="utf-8", errors="ignore") as f:
                        for line_num, line in enumerate(f, 1):
                            if regex.search(line):
                                results.append({
                                    "file": os.path.relpath(full_path, norm_dir),
                                    "line_number": line_num,
                                    "snippet": line.strip()[:200]
                                })
                                if len(results) >= max_matches:
                                    break
                except Exception:
                    continue

                if len(results) >= max_matches:
                    break
            if len(results) >= max_matches:
                break

        return {"success": True, "query": query, "total_matches": len(results), "matches": results}
    except Exception as e:
        return {"success": False, "error": str(e)}


# --- Remote Download ---

def download_file(url: str, destination: Optional[str] = None, filename: Optional[str] = None) -> Dict[str, Any]:
    """Download a remote file from a URL to local storage (defaults to user's Downloads directory)."""
    try:
        if not destination:
            user_downloads = os.path.join(os.path.expanduser("~"), "Downloads")
            destination = user_downloads

        os.makedirs(destination, exist_ok=True)

        if not filename:
            parsed = urllib.parse.urlparse(url)
            filename = os.path.basename(parsed.path)
            if not filename or "." not in filename:
                filename = f"download_{int(time.time())}.bin"

        target_path = os.path.join(destination, filename)

        with httpx.Client(timeout=30.0, follow_redirects=True) as client:
            resp = client.get(url)
            resp.raise_for_status()
            with open(target_path, "wb") as f:
                f.write(resp.content)

        return {
            "success": True,
            "url": url,
            "path": target_path,
            "filename": filename,
            "size_bytes": len(resp.content),
            "message": f"Successfully downloaded '{filename}' ({len(resp.content):,} bytes) to '{target_path}'"
        }
    except Exception as e:
        logger.error(f"Error downloading file from {url}: {e}")
        return {"success": False, "error": str(e), "url": url}


DEFAULT_FILE_CATEGORIES: Dict[str, List[str]] = {
    "Documents": [".pdf", ".docx", ".doc", ".txt", ".rtf", ".xlsx", ".xls", ".pptx", ".ppt", ".csv", ".odt"],
    "Images": [".png", ".jpg", ".jpeg", ".gif", ".bmp", ".svg", ".webp", ".ico", ".tiff", ".psd"],
    "Audio": [".mp3", ".wav", ".flac", ".aac", ".ogg", ".m4a", ".wma"],
    "Video": [".mp4", ".mkv", ".avi", ".mov", ".wmv", ".webm", ".flv", ".m4v"],
    "Archives": [".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz"],
    "Installers": [".exe", ".msi", ".dmg", ".pkg", ".deb", ".iso"],
    "Code": [".py", ".js", ".ts", ".html", ".css", ".json", ".yml", ".yaml", ".xml", ".sh", ".bat", ".ps1", ".c", ".cpp", ".java", ".rs"]
}


def organize_directory_by_type(
    directory_path: str = "~/Downloads",
    simulate: bool = False,
    categories: Optional[Dict[str, List[str]]] = None,
    **kwargs
) -> Dict[str, Any]:
    """
    Organize files in a directory (e.g. ~/Downloads or ~/Desktop) into categorized subfolders by extension.
    Categories default to: Documents, Images, Audio, Video, Archives, Installers, Code.
    Skips subdirectories, hidden files, and already organized folders.
    """
    target_dir = os.path.abspath(os.path.expanduser(directory_path))
    if not os.path.exists(target_dir):
        return {
            "success": False,
            "verified": False,
            "error": f"Directory not found: {directory_path}",
            "error_code": "DIRECTORY_NOT_FOUND"
        }
    if not os.path.isdir(target_dir):
        return {
            "success": False,
            "verified": False,
            "error": f"Path is not a directory: {directory_path}",
            "error_code": "NOT_A_DIRECTORY"
        }

    cat_map = categories or DEFAULT_FILE_CATEGORIES
    # Invert mapping: ext -> category
    ext_to_cat: Dict[str, str] = {}
    for cat_name, ext_list in cat_map.items():
        for ext in ext_list:
            clean_ext = ext.lower() if ext.startswith(".") else f".{ext.lower()}"
            ext_to_cat[clean_ext] = cat_name

    moves = []
    created_categories = set()

    try:
        items = os.listdir(target_dir)
        for item in items:
            src_path = os.path.join(target_dir, item)
            # Skip folders, hidden files, and system files
            if os.path.isdir(src_path) or item.startswith("."):
                continue

            _, ext = os.path.splitext(item)
            ext_lower = ext.lower()
            cat = ext_to_cat.get(ext_lower, "Other")

            dest_folder = os.path.join(target_dir, cat)
            dest_path = os.path.join(dest_folder, item)

            # Avoid collision
            if os.path.exists(dest_path) and os.path.abspath(src_path) != os.path.abspath(dest_path):
                base_name, f_ext = os.path.splitext(item)
                counter = 1
                while os.path.exists(os.path.join(dest_folder, f"{base_name}_{counter}{f_ext}")):
                    counter += 1
                dest_path = os.path.join(dest_folder, f"{base_name}_{counter}{f_ext}")

            moves.append({
                "file": item,
                "category": cat,
                "source": src_path,
                "destination": dest_path
            })
            created_categories.add(cat)

            if not simulate:
                os.makedirs(dest_folder, exist_ok=True)
                shutil.move(src_path, dest_path)

        action_label = "Simulated organizing" if simulate else "Successfully organized"
        return {
            "success": True,
            "verified": True,
            "directory": target_dir,
            "files_organized": len(moves),
            "simulated": simulate,
            "categories": sorted(list(created_categories)),
            "moves": moves,
            "data": {"count": len(moves), "simulated": simulate, "categories": sorted(list(created_categories))},
            "message": f"{action_label} {len(moves)} file(s) into {len(created_categories)} categories in '{directory_path}'"
        }
    except Exception as e:
        logger.error(f"Error organizing directory {directory_path}: {e}")
        return {"success": False, "verified": False, "error": str(e), "error_code": "ORGANIZE_ERROR"}


def register_file_tools(bridge: Any) -> None:
    """Register all file management tools into the MCP bridge."""
    bridge.register_manual_tool(
        name="read_file",
        description="Read lines or full contents of a file on the local filesystem",
        input_schema={
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Absolute or relative file path"},
                "start_line": {"type": "integer", "default": 1},
                "end_line": {"type": "integer", "description": "Optional end line index"}
            },
            "required": ["path"]
        },
        handler=read_file,
        server_name="files"
    )

    bridge.register_manual_tool(
        name="write_file",
        description="Write text content to a file. Does not overwrite existing files unless confirmed=True or overwrite=True.",
        input_schema={
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Destination file path"},
                "content": {"type": "string", "description": "Text content to write"},
                "overwrite": {"type": "boolean", "default": False, "description": "Whether to overwrite if file exists (default False)"},
                "confirmed": {"type": "boolean", "default": False, "description": "Explicit confirmation to overwrite existing file"}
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
                "path": {"type": "string", "default": "."},
                "recursive": {"type": "boolean", "default": False},
                "max_items": {"type": "integer", "default": 50}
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
                "directory": {"type": "string", "default": "."},
                "max_matches": {"type": "integer", "default": 25}
            },
            "required": ["pattern"]
        },
        handler=search_files,
        server_name="files"
    )

    bridge.register_manual_tool(
        name="delete_file",
        description="Permanently delete a file. REQUIRES confirmed=True (ask user for confirmation first)",
        input_schema={
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Path to the file to delete"},
                "confirmed": {"type": "boolean", "default": False, "description": "Set to True ONLY after user gives explicit confirmation"}
            },
            "required": ["path", "confirmed"]
        },
        handler=delete_file,
        server_name="files"
    )

    bridge.register_manual_tool(
        name="move_file",
        description="Move a file or folder to a new path or directory",
        input_schema={
            "type": "object",
            "properties": {
                "source_path": {"type": "string"},
                "destination_path": {"type": "string"}
            },
            "required": ["source_path", "destination_path"]
        },
        handler=move_file,
        server_name="files"
    )

    bridge.register_manual_tool(
        name="rename_file",
        description="Rename a file or directory in place",
        input_schema={
            "type": "object",
            "properties": {
                "source_path": {"type": "string"},
                "new_name": {"type": "string"}
            },
            "required": ["source_path", "new_name"]
        },
        handler=rename_file,
        server_name="files"
    )

    bridge.register_manual_tool(
        name="copy_file",
        description="Copy a file to a new destination",
        input_schema={
            "type": "object",
            "properties": {
                "source_path": {"type": "string"},
                "destination_path": {"type": "string"}
            },
            "required": ["source_path", "destination_path"]
        },
        handler=copy_file,
        server_name="files"
    )

    bridge.register_manual_tool(
        name="copy_directory",
        description="Recursively copy an entire folder",
        input_schema={
            "type": "object",
            "properties": {
                "source_path": {"type": "string"},
                "destination_path": {"type": "string"}
            },
            "required": ["source_path", "destination_path"]
        },
        handler=copy_directory,
        server_name="files"
    )

    bridge.register_manual_tool(
        name="create_directory",
        description="Create a new directory / folder",
        input_schema={
            "type": "object",
            "properties": {"path": {"type": "string"}},
            "required": ["path"]
        },
        handler=create_directory,
        server_name="files"
    )

    bridge.register_manual_tool(
        name="delete_directory",
        description="Delete a directory / folder recursively. REQUIRES confirmed=True (ask user for confirmation first)",
        input_schema={
            "type": "object",
            "properties": {
                "path": {"type": "string"},
                "recursive": {"type": "boolean", "default": True},
                "confirmed": {"type": "boolean", "default": False, "description": "Set to True ONLY after user gives explicit confirmation"}
            },
            "required": ["path", "confirmed"]
        },
        handler=delete_directory,
        server_name="files"
    )

    bridge.register_manual_tool(
        name="get_file_info",
        description="Get detailed file size, mime type, and creation/modification timestamps",
        input_schema={
            "type": "object",
            "properties": {"path": {"type": "string"}},
            "required": ["path"]
        },
        handler=get_file_info,
        server_name="files"
    )

    bridge.register_manual_tool(
        name="open_in_explorer",
        description="Reveal and highlight a file or folder in Windows File Explorer",
        input_schema={
            "type": "object",
            "properties": {"path": {"type": "string"}},
            "required": ["path"]
        },
        handler=open_in_explorer,
        server_name="files"
    )

    bridge.register_manual_tool(
        name="create_archive",
        description="Create a .zip archive from a file or directory",
        input_schema={
            "type": "object",
            "properties": {
                "source_path": {"type": "string"},
                "output_zip_path": {"type": "string", "description": "Optional output .zip path"}
            },
            "required": ["source_path"]
        },
        handler=create_archive,
        server_name="files"
    )

    bridge.register_manual_tool(
        name="extract_archive",
        description="Extract / unzip a .zip archive",
        input_schema={
            "type": "object",
            "properties": {
                "zip_path": {"type": "string"},
                "extract_to_dir": {"type": "string", "description": "Optional target folder"}
            },
            "required": ["zip_path"]
        },
        handler=extract_archive,
        server_name="files"
    )

    bridge.register_manual_tool(
        name="grep_files",
        description="Search for text or regex pattern across multiple files in a directory",
        input_schema={
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Text or regex query to find"},
                "directory": {"type": "string", "default": "."},
                "file_pattern": {"type": "string", "default": "*"},
                "max_matches": {"type": "integer", "default": 30}
            },
            "required": ["query"]
        },
        handler=grep_files,
        server_name="files"
    )

    bridge.register_manual_tool(
        name="download_file",
        description="Download a file from a URL to local storage or user's Downloads folder",
        input_schema={
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "Direct URL of the file to download"},
                "destination": {"type": "string", "description": "Destination directory (defaults to Downloads folder)"},
                "filename": {"type": "string", "description": "Optional custom filename to save as"}
            },
            "required": ["url"]
        },
        handler=download_file,
        server_name="files"
    )

    bridge.register_manual_tool(
        name="organize_directory_by_type",
        description="Organize files in a directory (like Downloads or Desktop) into categorized subfolders by file type (Documents, Images, Audio, Video, Archives, Installers, Code)",
        input_schema={
            "type": "object",
            "properties": {
                "directory_path": {"type": "string", "default": "~/Downloads", "description": "Directory to clean and categorize"},
                "simulate": {"type": "boolean", "default": False, "description": "Preview proposed folder organization without moving files"}
            }
        },
        handler=organize_directory_by_type,
        server_name="files"
    )
    bridge.register_manual_tool(
        name="organize_files",
        description="Organize files in a directory into categorized subfolders by file type (Documents, Images, Audio, Video, Archives, Installers, Code)",
        input_schema={
            "type": "object",
            "properties": {
                "directory_path": {"type": "string", "default": "~/Downloads", "description": "Directory to clean and categorize"},
                "simulate": {"type": "boolean", "default": False, "description": "Preview proposed folder organization without moving files"}
            }
        },
        handler=organize_directory_by_type,
        server_name="files"
    )
