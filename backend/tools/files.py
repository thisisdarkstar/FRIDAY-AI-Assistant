"""
File Operations Tools - Read, write, delete, list files
"""

import os
import logging
import shutil
from typing import List, Dict, Any
from pathlib import Path

logger = logging.getLogger(__name__)

DEFAULT_DOWNLOADS = os.path.join(os.path.expanduser("~"), "Downloads")


def read_file(file_path: str, encoding: str = "utf-8") -> dict:
    """Read file content."""
    try:
        with open(file_path, "r", encoding=encoding) as f:
            content = f.read()
        return {"success": True, "content": content, "path": file_path}
    except Exception as e:
        return {"success": False, "error": str(e)}


def write_file(file_path: str, content: str, encoding: str = "utf-8") -> dict:
    """Write content to file."""
    try:
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, "w", encoding=encoding) as f:
            f.write(content)
        return {"success": True, "path": file_path}
    except Exception as e:
        return {"success": False, "error": str(e)}


def delete_file(file_path: str) -> dict:
    """Delete file or directory."""
    try:
        if os.path.isdir(file_path):
            shutil.rmtree(file_path)
        else:
            os.remove(file_path)
        return {"success": True, "path": file_path}
    except Exception as e:
        return {"success": False, "error": str(e)}


def list_directory(dir_path: str = None) -> dict:
    """List directory contents."""
    try:
        if dir_path is None:
            dir_path = DEFAULT_DOWNLOADS
        
        items = []
        for item in os.listdir(dir_path):
            full_path = os.path.join(dir_path, item)
            items.append({
                "name": item,
                "is_dir": os.path.isdir(full_path),
                "size": os.path.getsize(full_path) if os.path.isfile(full_path) else 0
            })
        
        return {"success": True, "path": dir_path, "items": items}
    except Exception as e:
        return {"success": False, "error": str(e)}


def create_directory(dir_path: str) -> dict:
    """Create directory."""
    try:
        os.makedirs(dir_path, exist_ok=True)
        return {"success": True, "path": dir_path}
    except Exception as e:
        return {"success": False, "error": str(e)}


def file_exists(file_path: str) -> dict:
    """Check if file exists."""
    exists = os.path.exists(file_path)
    return {"success": True, "exists": exists, "path": file_path}


def get_file_info(file_path: str) -> dict:
    """Get file information."""
    try:
        stat = os.stat(file_path)
        return {
            "success": True,
            "path": file_path,
            "name": os.path.basename(file_path),
            "size": stat.st_size,
            "is_dir": os.path.isdir(file_path),
            "modified": stat.st_mtime,
        }
    except Exception as e:
        return {"success": False, "error": str(e)}
