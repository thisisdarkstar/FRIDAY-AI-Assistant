"""
Code Tools — write and execute code files for the FRIDAY coding agent.

Supported execution languages: python, javascript, batch, powershell
"""

import os
import sys
import logging
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Dict, List

logger = logging.getLogger(__name__)

# Language definitions — single source of truth shared with coding_agent.py
SUPPORTED_LANGUAGES: frozenset = frozenset([
    "python", "javascript", "js", "typescript", "ts",
    "html", "css", "batch", "bat", "powershell", "ps1",
])

LANGUAGE_NORMALISE: dict = {
    "js": "javascript",
    "ts": "typescript",
    "bat": "batch",
    "cmd": "batch",
    "ps1": "powershell",
}

CODE_TEMPLATES = {
    "python": '#!/usr/bin/env python3\n"""\\n{description}\\n"""\n\n',
    "javascript": "// {description}\n\n",
    "batch": "@echo off\nREM {description}\n\n",
    "powershell": "# {description}\n\n",
}

# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

_LANG_CMD: Dict[str, tuple] = {
    "python":     (lambda f: [sys.executable, f], ".py"),
    "javascript": (lambda f: ["node", f],         ".js"),
    "batch":      (lambda f: [f],                  ".bat"),
    "powershell": (lambda f: ["powershell", "-ExecutionPolicy", "Bypass", "-File", f], ".ps1"),
}


def _run_subprocess(language: str, code: str, timeout: int = 30) -> Dict[str, Any]:
    """Write code to a temp file, run it, return standardised result dict."""
    lang_cfg = _LANG_CMD.get(language)
    if lang_cfg is None:
        return {"success": False, "error": f"Unsupported language: {language}"}

    cmd_builder, suffix = lang_cfg
    use_shell = language == "batch"

    with tempfile.NamedTemporaryFile(
        mode="w", suffix=suffix, delete=False, encoding="utf-8"
    ) as f:
        f.write(code)
        temp_file = f.name

    try:
        result = subprocess.run(
            cmd_builder(temp_file),
            capture_output=True,
            text=True,
            timeout=timeout,
            shell=use_shell,
        )
        return {
            "success": result.returncode == 0,
            "output": result.stdout,
            "error": result.stderr or None,
            "returncode": result.returncode,
        }
    except FileNotFoundError as e:
        return {"success": False, "error": f"Runtime not found: {e}"}
    except subprocess.TimeoutExpired:
        return {"success": False, "error": f"Execution timed out ({timeout}s)"}
    except Exception as e:
        return {"success": False, "error": str(e)}
    finally:
        try:
            os.remove(temp_file)
        except OSError:
            pass


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def execute_code(code: str, language: str = "python", timeout: int = 30) -> Dict[str, Any]:
    """Execute code and return a result dict with success/output/error/returncode."""
    lang = LANGUAGE_NORMALISE.get(language.lower(), language.lower())
    return _run_subprocess(lang, code, timeout=timeout)


def create_code_file(
    filename: str,
    content: str = None,
    template: str = None,
    description: str = "",
) -> Dict[str, Any]:
    """Write generated code to ~/Desktop/Friday_Code/. Adds counter suffix on collision."""
    try:
        if template and template in CODE_TEMPLATES:
            content = CODE_TEMPLATES[template].format(description=description or "Generated code")

        if not content:
            content = CODE_TEMPLATES["python"].format(description=description or "Generated code")

        save_dir = Path(os.path.expanduser("~/Desktop/Friday_Code"))
        save_dir.mkdir(parents=True, exist_ok=True)

        # Add extension if filename has none
        if "." not in filename:
            filename += ".py"

        # Collision protection — append _2, _3, ... if file already exists
        stem, ext = filename.rsplit(".", 1)
        candidate = save_dir / filename
        counter = 2
        while candidate.exists():
            candidate = save_dir / f"{stem}_{counter}.{ext}"
            counter += 1

        candidate.write_text(content, encoding="utf-8")

        return {
            "success": True,
            "path": str(candidate),
            "filename": candidate.name,
            "content": content,
        }
    except Exception as e:
        logger.error("create_code_file error: %s", e)
        return {"success": False, "error": str(e)}
