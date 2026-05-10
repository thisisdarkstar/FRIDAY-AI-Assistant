"""Local I/O workflow helpers for clipboard, files, and downloads."""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any


def handle_clipboard(agent: Any, action: str) -> str:
    """Handle clipboard commands for a FridayAgent-like coordinator."""
    from backend.tools.clipboard import get_clipboard_history, read_clipboard, write_clipboard

    action_lower = action.lower().strip()

    if action_lower in {"history", "log", "past"}:
        history = get_clipboard_history()
        if history:
            entries = list(history)[-5:]
            lines = "\n".join(f"  {i + 1}. {entry[:80]}" for i, entry in enumerate(entries))
            return f"Recent clipboard items:\n{lines}"
        return "No clipboard history available."

    if action_lower.startswith(("write ", "copy ", "write_clipboard ")):
        payload = re.sub(
            r"^(?:write_clipboard|write|copy)\s+",
            "",
            action,
            flags=re.IGNORECASE,
        ).strip()
        if not payload:
            return "No text provided to copy."
        result = write_clipboard(payload)
        if isinstance(result, dict):
            if result.get("success"):
                return f"Copied to clipboard: {payload[:80]}"
            return agent._friendly_error_response(result.get("error"))
        if result:
            return f"Copied to clipboard: {payload[:80]}"
        return agent._friendly_error_response("clipboard write failed")

    content = read_clipboard()
    if content:
        preview = content[:300]
        suffix = "\u2026" if len(content) > 300 else ""
        return f"Clipboard contains: {preview}{suffix}"
    return "Clipboard is empty."


def handle_files(agent: Any, action: str) -> str:
    """Handle safe file commands for user directories."""
    from backend.tools.files import create_directory, list_directory

    action_lower = action.lower().strip()

    dir_map = {
        "downloads": Path.home() / "Downloads",
        "documents": Path.home() / "Documents",
        "desktop": Path.home() / "Desktop",
        "pictures": Path.home() / "Pictures",
        "music": Path.home() / "Music",
        "videos": Path.home() / "Videos",
    }

    if action_lower.startswith("list"):
        tail = action_lower[4:].strip()
        target_path = dir_map.get(tail, dir_map["downloads"])
        result = list_directory(str(target_path))
        if result.get("success"):
            items = result.get("items", [])
            if not items:
                return f"No files found in {target_path.name}."
            names = [item["name"] for item in items[:15]]
            total = len(result["items"])
            suffix = f" (showing 15 of {total})" if total > 15 else ""
            return f"Files in {target_path.name}{suffix}: {', '.join(names)}"
        return agent._friendly_error_response(result.get("error"))

    if action_lower.startswith(("create folder", "make folder", "new folder")):
        folder_name = re.sub(
            r"^(?:create|make|new)\s+folder\s*",
            "",
            action,
            flags=re.IGNORECASE,
        ).strip()
        if not folder_name or any(char in folder_name for char in (os.sep, "/", "\\", "..")):
            return "Invalid folder name."
        target = str(Path.home() / "Downloads" / folder_name)
        result = create_directory(target)
        if result.get("success"):
            return f"Created folder '{folder_name}' in Downloads."
        return agent._friendly_error_response(result.get("error"))

    return "File command not recognised. Try: 'list downloads', 'list desktop', 'create folder my project'."


def handle_download(agent: Any, action: str) -> str:
    """Handle download commands for a FridayAgent-like coordinator."""
    from backend.tools.downloader import (
        download_candidate,
        download_file,
        download_youtube,
        find_download_candidates,
    )

    action = action.strip()
    action_lower = action.lower()

    if not action:
        return "Download query is missing."

    if action_lower.startswith("download_from_query "):
        action = action[len("download_from_query "):].strip()
        action_lower = action.lower()

    if action_lower.startswith("download_from_cache "):
        raw_index = action[len("download_from_cache "):].strip()
        from backend.tools.downloader import download_from_cache

        result = download_from_cache(raw_index)
        if result.get("success"):
            agent._remember_downloaded_path(result.get("path"))
            if result.get("message"):
                return result["message"]
            filename = result.get("filename") or result.get("title") or "file"
            path = result.get("path") or "Downloads"
            return f"Downloaded {filename} to {path}."
        return agent._friendly_error_response(
            result.get("error", "Unknown error"),
            context="download",
        )

    if action_lower.startswith("query "):
        action = action[6:].strip()
        action_lower = action.lower()

    if "result " in action_lower or re.search(
        r"\b(first|1st|second|2nd|third|3rd|fourth|4th|fifth|5th)\b",
        action_lower,
    ):
        candidate, error = agent._resolve_download_candidate_reference(action_lower)
        if error:
            return error
        result = download_candidate(candidate)
        if result.get("success"):
            agent._remember_downloaded_path(result.get("path"))
            if result.get("message"):
                return result["message"]
            return f"Downloaded {result.get('filename')} to {result.get('path')}."
        return agent._friendly_error_response(result.get("error"), context="download")

    # URL-based download: detect YouTube by the URL, not surrounding text.
    if "http://" in action_lower or "https://" in action_lower:
        urls = re.findall(r"https?://[^\s]+", action)
        if urls:
            url = urls[0]
            if "youtube.com" in url or "youtu.be" in url:
                result = download_youtube(url)
                if result.get("success"):
                    agent._remember_downloaded_path(result.get("path"))
                    return f"Downloaded {result.get('title')}."
                return agent._friendly_error_response(result.get("error"), context="download")
            result = download_file(url)
            if result.get("success"):
                agent._remember_downloaded_path(result.get("path"))
                return f"Downloaded {result.get('filename')} to {result.get('path')}."
            return agent._friendly_error_response(result.get("error"), context="download")

    content_kind = agent._infer_download_kind(action)
    requested_ext = agent._extract_requested_extension(action)
    result = find_download_candidates(
        action,
        content_kind=content_kind,
        file_ext=requested_ext,
        provider="auto",
        max_results=5,
    )
    if not result.get("success"):
        return agent._friendly_error_response(
            result.get("error", "No candidates found."),
            context="download",
        )

    agent._remember_download_candidates(action, result.get("candidates", []))
    for_speech = getattr(agent, "_last_source", "text") == "voice"
    return agent._summarize_download_candidates(
        result.get("candidates", []),
        for_speech=for_speech,
    )

