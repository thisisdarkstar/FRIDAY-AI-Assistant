"""
Code Tools — write and execute code files for the FRIDAY coding agent.

Supported execution languages: python, javascript, batch, powershell, bash
"""

import os
import sys
import logging
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional

from backend.tools.coding import build_scrubbed_env

logger = logging.getLogger(__name__)

# Language definitions — single source of truth shared with coding_agent.py
SUPPORTED_LANGUAGES: frozenset = frozenset([
    "python", "javascript", "js", "typescript", "ts",
    "html", "css", "batch", "bat", "powershell", "ps1",
    "bash", "sh",
])

LANGUAGE_NORMALISE: Dict[str, str] = {
    "js": "javascript",
    "ts": "typescript",
    "bat": "batch",
    "cmd": "batch",
    "ps1": "powershell",
    "sh": "bash",
}

CODE_TEMPLATES: Dict[str, str] = {
    "python": '#!/usr/bin/env python3\n"""\n{description}\n"""\n\n',
    "javascript": "// {description}\n\n",
    "batch": "@echo off\nREM {description}\n\n",
    "powershell": "# {description}\n\n",
    "bash": "#!/usr/bin/env bash\n# {description}\n\n",
    "html": "<!DOCTYPE html>\n<html>\n<head>\n  <title>{description}</title>\n</head>\n<body>\n</body>\n</html>\n",
    "css": "/* {description} */\n\n",
}

# ---------------------------------------------------------------------------
# Execution helpers
# ---------------------------------------------------------------------------

_LANG_CMD: Dict[str, tuple] = {
    "python":     (lambda f: [sys.executable, "-I", f], ".py"),
    "javascript": (lambda f: ["node", f],               ".js"),
    "batch":      (lambda f: [f],                        ".bat"),
    "powershell": (lambda f: ["powershell", "-ExecutionPolicy", "Bypass", "-File", f], ".ps1"),
    "bash":       (lambda f: ["bash", f],                ".sh"),
}


def _run_subprocess(language: str, code: str, timeout: int = 30) -> Dict[str, Any]:
    """Write code to a temp file, run it in an isolated scrubbed env, return standardized result dict."""
    lang_cfg = _LANG_CMD.get(language)
    if lang_cfg is None:
        return {"success": False, "error": f"Unsupported execution language: {language}"}

    cmd_builder, suffix = lang_cfg
    use_shell = language == "batch"

    temp_dir = tempfile.mkdtemp(prefix="friday_exec_")
    temp_file = os.path.join(temp_dir, f"code{suffix}")

    try:
        with open(temp_file, "w", encoding="utf-8") as f:
            f.write(code)

        result = subprocess.run(
            cmd_builder(temp_file),
            capture_output=True,
            text=True,
            timeout=timeout,
            shell=use_shell,
            cwd=temp_dir,
            env=build_scrubbed_env(),
        )
        return {
            "success": result.returncode == 0,
            "output": result.stdout.strip(),
            "error": result.stderr.strip() or None,
            "returncode": result.returncode,
        }
    except FileNotFoundError as e:
        return {"success": False, "error": f"Runtime interpreter not found: {e}", "returncode": -1}
    except subprocess.TimeoutExpired:
        return {"success": False, "error": f"Execution timed out ({timeout}s)", "returncode": -1}
    except Exception as e:
        return {"success": False, "error": str(e), "returncode": -1}
    finally:
        try:
            if os.path.exists(temp_file):
                os.remove(temp_file)
            if os.path.isdir(temp_dir):
                import shutil
                shutil.rmtree(temp_dir, ignore_errors=True)
        except Exception:
            pass


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def execute_code(code: str, language: str = "python", timeout: int = 30) -> Dict[str, Any]:
    """Execute code snippet in the specified language runtime and return output."""
    lang = LANGUAGE_NORMALISE.get(language.lower(), language.lower())
    return _run_subprocess(lang, code, timeout=timeout)


def create_code_file(
    filename: str,
    content: Optional[str] = None,
    template: Optional[str] = None,
    description: str = "",
    save_dir: Optional[str] = None,
) -> Dict[str, Any]:
    """Write generated code to ~/Desktop/Friday_Code/ (or fallback). Adds counter suffix on collision."""
    try:
        if template and template in CODE_TEMPLATES:
            content = CODE_TEMPLATES[template].format(description=description or "Generated code")

        if not content:
            content = CODE_TEMPLATES["python"].format(description=description or "Generated code")

        if save_dir:
            target_dir = Path(os.path.abspath(os.path.expanduser(save_dir)))
        else:
            desktop_dir = Path(os.path.expanduser("~/Desktop/Friday_Code"))
            try:
                desktop_dir.mkdir(parents=True, exist_ok=True)
                target_dir = desktop_dir
            except Exception:
                target_dir = Path("data/generated_code").resolve()
                target_dir.mkdir(parents=True, exist_ok=True)

        target_dir.mkdir(parents=True, exist_ok=True)

        # Add extension if filename has none
        if "." not in filename:
            filename += ".py"

        # Collision protection — append _2, _3, ... if file already exists
        stem, ext = filename.rsplit(".", 1)
        candidate = target_dir / filename
        counter = 2
        while candidate.exists():
            candidate = target_dir / f"{stem}_{counter}.{ext}"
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


def run_coding_task(query: str) -> Dict[str, Any]:
    """
    Generate code, check syntax, execute in sandbox, auto-heal errors, and save verified file.
    """
    try:
        from backend.core.coding_agent import get_coding_agent
        agent = get_coding_agent()
        result = agent.build(query)
        return {
            "success": result.success,
            "language": result.language,
            "attempts": result.attempts,
            "file_path": result.file_path,
            "output": result.output,
            "error": result.error,
            "code": result.code,
            "message": f"Code successfully generated and verified in {result.file_path}" if result.success else f"Coding task failed: {result.error}"
        }
    except Exception as e:
        logger.error(f"Error in run_coding_task: {e}")
        return {"success": False, "error": str(e)}


def register_code_tools(bridge: Any) -> None:
    """Register code generation and execution tools into MCP bridge."""
    bridge.register_manual_tool(
        name="run_coding_task",
        description="Autonomous coding agent: generates code from prompt, validates syntax, executes in sandbox, self-debugs/fixes up to 3 times, and saves the verified code",
        input_schema={
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "The coding task or program description to build"}
            },
            "required": ["query"]
        },
        handler=run_coding_task,
        server_name="coding"
    )

    bridge.register_manual_tool(
        name="execute_code",
        description="Execute code in python, javascript, batch, powershell, or bash in an isolated environment",
        input_schema={
            "type": "object",
            "properties": {
                "code": {"type": "string", "description": "Raw source code to execute"},
                "language": {"type": "string", "description": "Language runtime (python, javascript, batch, powershell, bash)", "default": "python"},
                "timeout": {"type": "integer", "description": "Timeout in seconds (default: 30)", "default": 30}
            },
            "required": ["code"]
        },
        handler=execute_code,
        server_name="coding"
    )

    bridge.register_manual_tool(
        name="create_code_file",
        description="Create and save a new code file to disk with collision protection",
        input_schema={
            "type": "object",
            "properties": {
                "filename": {"type": "string", "description": "Filename (e.g. script.py, app.js)"},
                "content": {"type": "string", "description": "Content of the file"},
                "template": {"type": "string", "description": "Optional template name"},
                "description": {"type": "string", "description": "Description to place in file header"}
            },
            "required": ["filename"]
        },
        handler=create_code_file,
        server_name="coding"
    )
