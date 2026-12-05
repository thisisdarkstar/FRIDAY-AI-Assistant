"""
FRIDAY Second Brain (Markdown Vault) Manager
Connects FRIDAY to a local folder of Markdown notes (e.g. Obsidian vault or notes repo)
with AGENTS.md rule loading, read-only _raw/ protection, and fast keyword search.
"""

import logging
import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

from backend.memory.store import memory_store

logger = logging.getLogger(__name__)

PREF_SECOND_BRAIN_DIR = "second_brain_dir"
MAX_RULES_CHARS = 4000
MAX_NOTE_READ_CHARS = 12000

VAULT_SUBDIRS = {
    "_context": "# Context Index\n\nSummarized memory, decisions, and active context notes.\n",
    "_raw": "# Raw Evidence (Read-Only)\n\nReference files here are cited, never modified by FRIDAY.\n",
    "_research": "# Research\n\nResearch write-ups and synthesized reports.\n",
    "projects": "# Projects\n\nProject-specific notes and plans.\n",
}

DEFAULT_AGENTS_MD = """# AGENTS.md

- Read `_context/index.md` first when looking for background notes.
- Cite `_raw/` evidence, never edit or overwrite files inside `_raw/`.
- Save new research outputs in `_research/` and project notes in `projects/`.
"""


def get_second_brain_dir() -> Optional[Path]:
    """Return the configured Second Brain vault directory if it exists, else None."""
    raw = memory_store.get_preference(PREF_SECOND_BRAIN_DIR)
    if not raw or not isinstance(raw, str):
        return None
    p = Path(os.path.expanduser(raw.strip())).resolve()
    if p.is_dir():
        return p
    return None


def configure_second_brain_dir(folder_path: str, create_structure: bool = True) -> Dict[str, Any]:
    """Validate, optionally scaffold, and persist the Second Brain folder path."""
    raw = (folder_path or "").strip().strip('"').strip("'")
    if not raw:
        memory_store.delete_preference(PREF_SECOND_BRAIN_DIR)
        return {"success": True, "configured": False, "message": "Second Brain vault disconnected."}

    target = Path(os.path.expanduser(raw)).resolve()
    if target.exists() and not target.is_dir():
        return {"success": False, "error": f"Path is a file, not a folder: {target}"}

    if create_structure:
        target.mkdir(parents=True, exist_ok=True)
        agents_file = target / "AGENTS.md"
        if not agents_file.exists():
            agents_file.write_text(DEFAULT_AGENTS_MD, encoding="utf-8")
        for sub, starter in VAULT_SUBDIRS.items():
            sub_dir = target / sub
            sub_dir.mkdir(parents=True, exist_ok=True)
            idx = sub_dir / "index.md"
            if not idx.exists():
                idx.write_text(starter, encoding="utf-8")
    elif not target.is_dir():
        return {"success": False, "error": f"Folder does not exist: {target}"}

    memory_store.set_preference(PREF_SECOND_BRAIN_DIR, str(target))
    return {
        "success": True,
        "configured": True,
        "path": str(target),
        "has_agents_md": (target / "AGENTS.md").is_file(),
    }


def load_second_brain_rules() -> Optional[str]:
    """Load AGENTS.md (or CLAUDE.md) from the configured vault, capped for prompt safety."""
    root = get_second_brain_dir()
    if not root:
        return None
    for name in ("AGENTS.md", "CLAUDE.md"):
        candidate = root / name
        if candidate.is_file():
            try:
                text = candidate.read_text(encoding="utf-8-sig").strip()
                if text:
                    if len(text) > MAX_RULES_CHARS:
                        text = text[:MAX_RULES_CHARS] + "\n... [truncated]"
                    return f"[Second Brain Vault: {root} | Rules from {name}]\n{text}"
            except Exception as e:
                logger.warning(f"[SecondBrain] Failed reading {candidate}: {e}")
    return f"[Second Brain Vault: {root} | No AGENTS.md found]"


def _resolve_vault_path(relative_path: str) -> Path:
    """Resolve a relative path strictly inside the configured Second Brain vault."""
    root = get_second_brain_dir()
    if not root:
        raise ValueError("Second Brain vault is not configured. Call configure_second_brain first.")
    clean = (relative_path or "").strip().lstrip("/\\")
    if not clean:
        raise ValueError("Relative path cannot be empty.")
    target = (root / clean).resolve()
    if target != root and root not in target.parents:
        raise ValueError("Path escapes the Second Brain vault.")
    return target


def _is_raw_path(target: Path, root: Path) -> bool:
    """Return True if target resides inside the read-only _raw/ directory."""
    try:
        rel = target.relative_to(root)
        return len(rel.parts) > 0 and rel.parts[0].lower() == "_raw"
    except ValueError:
        return False


def search_second_brain_notes(query: str, max_results: int = 8) -> Dict[str, Any]:
    """Search markdown/text notes in the configured Second Brain vault."""
    root = get_second_brain_dir()
    if not root:
        return {"success": False, "error": "Second Brain vault is not configured."}

    terms = [t.lower() for t in re.findall(r"\w+", query or "") if len(t) >= 2]
    matches: List[Dict[str, Any]] = []
    exts = {".md", ".markdown", ".txt"}

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if not d.startswith(".git") and d != "node_modules"]
        for fname in filenames:
            if Path(fname).suffix.lower() not in exts:
                continue
            fpath = Path(dirpath) / fname
            rel = str(fpath.relative_to(root)).replace("\\", "/")
            try:
                content = fpath.read_text(encoding="utf-8", errors="ignore")
            except Exception:
                continue
            lower_content = content.lower()
            lower_rel = rel.lower()
            score = sum(3 for t in terms if t in lower_rel) + sum(lower_content.count(t) for t in terms)
            if not terms or score > 0:
                snippet = ""
                if terms:
                    for t in terms:
                        idx = lower_content.find(t)
                        if idx != -1:
                            start = max(0, idx - 80)
                            end = min(len(content), idx + 180)
                            snippet = content[start:end].replace("\n", " ").strip()
                            break
                if not snippet:
                    snippet = content[:200].replace("\n", " ").strip()
                matches.append({"path": rel, "score": score, "snippet": snippet})

    matches.sort(key=lambda m: m["score"], reverse=True)
    return {
        "success": True,
        "vault": str(root),
        "count": len(matches[:max_results]),
        "results": matches[:max_results],
    }


def read_second_brain_note(relative_path: str) -> Dict[str, Any]:
    """Read a note from the Second Brain vault."""
    try:
        target = _resolve_vault_path(relative_path)
        if not target.is_file():
            return {"success": False, "error": f"Note not found: {relative_path}"}
        text = target.read_text(encoding="utf-8", errors="replace")
        truncated = len(text) > MAX_NOTE_READ_CHARS
        if truncated:
            text = text[:MAX_NOTE_READ_CHARS] + "\n... [truncated]"
        return {"success": True, "path": relative_path, "content": text, "truncated": truncated}
    except Exception as e:
        return {"success": False, "error": str(e)}


def write_second_brain_note(relative_path: str, content: str, append: bool = False) -> Dict[str, Any]:
    """Write or append a note inside the Second Brain vault (strictly forbids modifying _raw/)."""
    try:
        root = get_second_brain_dir()
        if not root:
            return {"success": False, "error": "Second Brain vault is not configured."}
        target = _resolve_vault_path(relative_path)
        if _is_raw_path(target, root):
            return {
                "success": False,
                "error": "Safety rule: `_raw/` is strictly read-only evidence and cannot be modified.",
            }
        target.parent.mkdir(parents=True, exist_ok=True)
        if append and target.exists():
            existing = target.read_text(encoding="utf-8", errors="replace")
            sep = "" if (not existing or existing.endswith("\n")) else "\n"
            target.write_text(existing + sep + content, encoding="utf-8")
        else:
            target.write_text(content, encoding="utf-8")
        return {
            "success": True,
            "path": str(target.relative_to(root)).replace("\\", "/"),
            "bytes": len(content.encode("utf-8")),
            "appended": append,
        }
    except Exception as e:
        return {"success": False, "error": str(e)}
