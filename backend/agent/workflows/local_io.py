"""Local I/O workflow helpers for clipboard, files, and downloads."""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any


def _clipboard_llm_op(agent: Any, content: str, op: str, extra: str = "") -> str:
    """Run an LLM operation (summarize/translate/search) on clipboard content."""
    try:
        from backend.core.llm import chat_completion
        prompt_map = {
            "summarize": (
                "Summarize the following text in 2-3 concise sentences, preserving key facts:",
                content[:3000],
            ),
            "translate": (
                f"Translate the following text to {extra or 'English'}. "
                "Output only the translated text, nothing else:",
                content[:3000],
            ),
            "search": (
                "Extract the most important searchable topic or question from this text. "
                "Output only a short search query (5 words max):",
                content[:1000],
            ),
        }
        system_prompt, user_content = prompt_map.get(op, ("Process this text:", content[:3000]))
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content},
        ]
        result = chat_completion(messages, temperature=0.3)
        return (result or "").strip()
    except Exception as exc:
        import logging
        logging.getLogger(__name__).warning("[clipboard_llm_op] %s failed: %s", op, exc)
        return ""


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

    # Summarize clipboard content
    if action_lower in {"summarize", "summarise", "summary", "tldr", "tl;dr"}:
        content = read_clipboard()
        if not content or not content.strip():
            return "Clipboard is empty, Boss. Nothing to summarize."
        summary = _clipboard_llm_op(agent, content, "summarize")
        if not summary:
            return "Couldn't summarize the clipboard content right now, Boss."
        return f"Clipboard summary: {summary}"

    # Translate clipboard content
    translate_match = re.match(r"^translate(?:\s+to\s+(?P<lang>\w+))?$", action_lower)
    if translate_match:
        content = read_clipboard()
        if not content or not content.strip():
            return "Clipboard is empty, Boss. Nothing to translate."
        lang = (translate_match.group("lang") or "English").capitalize()
        translated = _clipboard_llm_op(agent, content, "translate", extra=lang)
        if not translated:
            return "Couldn't translate the clipboard content right now, Boss."
        return f"Translation ({lang}):\n{translated}"

    # Search for clipboard content
    if action_lower in {"search", "search for it", "search this", "look this up"}:
        content = read_clipboard()
        if not content or not content.strip():
            return "Clipboard is empty, Boss. Nothing to search."
        query = _clipboard_llm_op(agent, content, "search")
        if not query:
            query = content[:80].strip()
        return agent._handle_search_request(query, provider="auto", kind="web")

    content = read_clipboard()
    if content:
        preview = content[:300]
        suffix = "\u2026" if len(content) > 300 else ""
        return f"Clipboard contains: {preview}{suffix}"
    return "Clipboard is empty."


_NAMED_DIRS: dict[str, Path] = {
    "downloads": Path.home() / "Downloads",
    "download": Path.home() / "Downloads",
    "desktop": Path.home() / "Desktop",
    "documents": Path.home() / "Documents",
    "document": Path.home() / "Documents",
    "docs": Path.home() / "Documents",
    "pictures": Path.home() / "Pictures",
    "picture": Path.home() / "Pictures",
    "photos": Path.home() / "Pictures",
    "music": Path.home() / "Music",
    "videos": Path.home() / "Videos",
    "video": Path.home() / "Videos",
    "movies": Path.home() / "Videos",
}

_DRIVE_RE = re.compile(r"^[a-zA-Z]:[/\\]", )


def _resolve_location(location: str) -> Path | None:
    """Resolve a named dir or absolute path to a Path. Returns None if unrecognised."""
    loc = location.strip().lower()
    if loc in _NAMED_DIRS:
        return _NAMED_DIRS[loc]
    # Drive-letter path: C:\, D:\, etc.
    if _DRIVE_RE.match(location.strip()):
        return Path(location.strip())
    return None


def handle_files(agent: Any, action: str) -> str:
    """Handle safe file commands for user directories."""
    from backend.tools.files import create_directory, list_directory

    action_lower = action.lower().strip()

    list_dir_map = {k: v for k, v in _NAMED_DIRS.items()}

    if action_lower.startswith("list"):
        tail = action_lower[4:].strip()
        target_path = list_dir_map.get(tail, list_dir_map["downloads"])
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

    _CREATE_PREFIXES = (
        "create folder", "make folder", "new folder",
        "create directory", "make directory", "new directory",
    )
    if any(action_lower.startswith(p) for p in _CREATE_PREFIXES):
        # Strip the verb+noun prefix to get: "[name] [in location]" or just "[name]"
        tail = re.sub(
            r"^(?:create|make|new)\s+(?:a\s+)?(?:folder|directory)\s*",
            "",
            action,
            flags=re.IGNORECASE,
        ).strip()

        # Parse optional "in/on/at/inside/under <location>" suffix
        loc_match = re.search(
            r"\s+(?:in|on|at|inside|under)\s+(?P<loc>.+)$",
            tail,
            re.IGNORECASE,
        )
        if loc_match:
            folder_name = tail[: loc_match.start()].strip()
            location_raw = loc_match.group("loc").strip()
        else:
            folder_name = tail
            location_raw = ""

        # Validate folder name
        def _bad_name(n: str) -> bool:
            return not n or any(ch in n for ch in (os.sep, "/", "\\", ".."))

        # Case 1: no name at all → ask for name and location
        if not folder_name:
            from backend.core.interaction_session import InteractionChoice

            prompt = (
                "Where should I create the folder? "
                "Say a location: Downloads, Desktop, Documents, Pictures, Music, Videos, or a drive path."
            )
            agent.interactions.set(
                "folder_name_and_location",
                prompt,
                payload={"folder_name": ""},
                choices=[
                    InteractionChoice("downloads", "Downloads", ("download",), "~/Downloads"),
                    InteractionChoice("desktop", "Desktop", (), "~/Desktop"),
                    InteractionChoice("documents", "Documents", ("docs", "document"), "~/Documents"),
                    InteractionChoice("pictures", "Pictures", ("photos", "photo", "picture"), "~/Pictures"),
                    InteractionChoice("music", "Music", (), "~/Music"),
                    InteractionChoice("videos", "Videos", ("video", "movies", "movie"), "~/Videos"),
                    InteractionChoice("cancel", "Cancel", ("no", "never mind", "nevermind"), "Do nothing"),
                ],
            )
            return prompt

        if _bad_name(folder_name):
            return "That doesn't look like a valid folder name, Boss."

        # Case 2: name given but no location → ask where
        if not location_raw:
            from backend.core.interaction_session import InteractionChoice

            prompt = (
                f"Where should I create the folder '{folder_name}'? "
                "Say: Downloads, Desktop, Documents, Pictures, Music, Videos, or a drive path."
            )
            agent.interactions.set(
                "folder_location_choice",
                prompt,
                payload={"folder_name": folder_name},
                choices=[
                    InteractionChoice("downloads", "Downloads", ("download",), "~/Downloads"),
                    InteractionChoice("desktop", "Desktop", (), "~/Desktop"),
                    InteractionChoice("documents", "Documents", ("docs", "document"), "~/Documents"),
                    InteractionChoice("pictures", "Pictures", ("photos", "photo", "picture"), "~/Pictures"),
                    InteractionChoice("music", "Music", (), "~/Music"),
                    InteractionChoice("videos", "Videos", ("video", "movies", "movie"), "~/Videos"),
                    InteractionChoice("cancel", "Cancel", ("no", "never mind", "nevermind"), "Do nothing"),
                ],
            )
            return prompt

        # Case 3: name and location both provided
        parent = _resolve_location(location_raw)
        if parent is None:
            return (
                f"I don't recognise '{location_raw}' as a location, Boss. "
                "Try: Downloads, Desktop, Documents, Pictures, Music, Videos, or a drive path like C:\\."
            )
        target = str(parent / folder_name)
        result = create_directory(target)
        if result.get("success"):
            return f"Created folder '{folder_name}' in {parent.name}."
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

