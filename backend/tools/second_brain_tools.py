"""
FRIDAY Second Brain Tools
Exposes Markdown vault configuration, search, read, and safe write tools to the agent.
"""

from typing import Any
from backend.memory.second_brain import (
    configure_second_brain_dir,
    search_second_brain_notes,
    read_second_brain_note,
    write_second_brain_note,
)


def configure_second_brain(folder_path: str, create_structure: bool = True) -> dict:
    """Connect FRIDAY to a local Markdown Second Brain / Obsidian notes folder."""
    return configure_second_brain_dir(folder_path=folder_path, create_structure=create_structure)


def search_second_brain(query: str, max_results: int = 8) -> dict:
    """Search notes inside the user's configured Second Brain markdown vault."""
    return search_second_brain_notes(query=query, max_results=max_results)


def read_second_brain(relative_path: str) -> dict:
    """Read a markdown note from the Second Brain vault by relative path (e.g. '_context/index.md')."""
    return read_second_brain_note(relative_path=relative_path)


def write_second_brain(relative_path: str, content: str, append: bool = False) -> dict:
    """Write or append a markdown note in the Second Brain vault (_raw/ is strictly read-only)."""
    return write_second_brain_note(relative_path=relative_path, content=content, append=append)


def register_second_brain_tools(bridge: Any) -> None:
    """Register Second Brain vault tools with the MCP bridge."""
    bridge.register_manual_tool(
        name="configure_second_brain",
        description="Connect FRIDAY to a local Markdown Second Brain / Obsidian vault folder and optionally initialize AGENTS.md, _context, _raw, _research, and projects.",
        input_schema={
            "type": "object",
            "properties": {
                "folder_path": {"type": "string", "description": "Absolute path to the notes/vault folder (or empty string to disconnect)."},
                "create_structure": {"type": "boolean", "description": "Create AGENTS.md and starter subfolders if missing (default true)."},
            },
            "required": ["folder_path"],
        },
        handler=configure_second_brain,
        server_name="second_brain",
    )
    bridge.register_manual_tool(
        name="search_second_brain",
        description="Search the user's Second Brain markdown vault for relevant notes, decisions, or project context.",
        input_schema={
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Keywords to search across vault filenames and note contents."},
                "max_results": {"type": "integer", "description": "Maximum matching notes to return (default 8)."},
            },
            "required": ["query"],
        },
        handler=search_second_brain,
        server_name="second_brain",
    )
    bridge.register_manual_tool(
        name="read_second_brain",
        description="Read a specific markdown note from the Second Brain vault by relative path (e.g. '_context/index.md').",
        input_schema={
            "type": "object",
            "properties": {
                "relative_path": {"type": "string", "description": "Path relative to the Second Brain vault root."},
            },
            "required": ["relative_path"],
        },
        handler=read_second_brain,
        server_name="second_brain",
    )
    bridge.register_manual_tool(
        name="write_second_brain",
        description="Write or append a markdown note in the Second Brain vault (e.g. '_research/topic.md' or '_context/notes.md'). Writing inside '_raw/' is blocked.",
        input_schema={
            "type": "object",
            "properties": {
                "relative_path": {"type": "string", "description": "Path relative to the Second Brain vault root."},
                "content": {"type": "string", "description": "Markdown content to write."},
                "append": {"type": "boolean", "description": "Append to existing file instead of overwriting (default false)."},
            },
            "required": ["relative_path", "content"],
        },
        handler=write_second_brain,
        server_name="second_brain",
    )
