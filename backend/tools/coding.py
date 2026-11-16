"""
FRIDAY Developer & Code Execution Tools
Executes shell / PowerShell terminal commands, runs isolated Python snippets,
handles Git version control (status, diff, commit, branch, log), package management (pip/npm),
and applies surgical code patches.
"""

import logging
import os
import subprocess
import sys
import tempfile
from typing import Any, Dict, List, Optional

import re

logger = logging.getLogger(__name__)


DESTRUCTIVE_COMMAND_KEYWORDS = [
    "shutdown", "restart-computer", "stop-computer", "reboot",
    "format-volume", "clear-disk", "initialize-disk"
]

DESTRUCTIVE_COMMAND_PATTERNS = [
    re.compile(r'\bformat\s+[a-zA-Z]:', re.IGNORECASE),
    re.compile(r'\bdiskpart\b', re.IGNORECASE),
    re.compile(r'\b(rmdir|rd)\s+/[sS]', re.IGNORECASE),
    re.compile(r'\bdel\s+.*(/[fF]/[sS]|/[sS]/[fF])', re.IGNORECASE),
    re.compile(r'\b(remove-item|ri|rm)\s+.*-recurse.*-force', re.IGNORECASE),
    # Expanded coverage: deletion, remote-code download+exec, service/registry tampering.
    re.compile(r'\bremove-item\b', re.IGNORECASE),
    re.compile(r'\brm\s+-rf\b', re.IGNORECASE),
    re.compile(r'\bdel\s+/[a-z]', re.IGNORECASE),
    re.compile(r'\b(icacls|takeown)\b', re.IGNORECASE),
    re.compile(r'\breg\s+(delete|add)\b', re.IGNORECASE),
    re.compile(r'\b(sc|net)\s+(stop|delete|config)\b', re.IGNORECASE),
    re.compile(r'\bbcdedit\b', re.IGNORECASE),
    re.compile(r'\bcipher\s+/w', re.IGNORECASE),
    # Remote-code-execution chains (download then pipe to interpreter): the classic RCE pattern.
    re.compile(r'(invoke-webrequest|iwr|curl|wget|invoke-expression|iex).*\|\s*(iex|invoke-expression|powershell|cmd|bash|sh)\b', re.IGNORECASE),
    re.compile(r'\b(iex|invoke-expression)\b', re.IGNORECASE),
    re.compile(r'downloadstring\s*\(', re.IGNORECASE),
]


# Secret-bearing environment variable names/suffixes that must NOT be inherited by
# arbitrary/LLM-synthesized code executed in the "sandbox".
_SECRET_ENV_EXACT = {
    "GROQ_API_KEY", "OPENAI_API_KEY", "OPENROUTER_API_KEY", "ANTHROPIC_API_KEY",
    "HF_TOKEN", "HUGGINGFACE_TOKEN", "FRIDAY_SESSION_TOKEN", "AWS_SECRET_ACCESS_KEY",
    "AWS_ACCESS_KEY_ID", "AWS_SESSION_TOKEN",
}
_SECRET_ENV_SUFFIXES = ("_API_KEY", "_TOKEN", "_SECRET", "_PASSWORD", "_CREDENTIAL", "_CREDENTIALS")


def build_scrubbed_env() -> Dict[str, str]:
    """
    Build an execution environment for untrusted/arbitrary code that:
      - strips secret-bearing variables (API keys, tokens, passwords),
      - clears PYTHONPATH so the FRIDAY backend package is NOT importable,
      - disables user site-packages so injected code cannot pick up unexpected modules.
    Keeps only what a benign script needs (PATH, SystemRoot, TEMP, etc.).
    """
    scrubbed: Dict[str, str] = {}
    for k, v in os.environ.items():
        ku = k.upper()
        if ku in _SECRET_ENV_EXACT:
            continue
        if any(ku.endswith(sfx) for sfx in _SECRET_ENV_SUFFIXES):
            continue
        scrubbed[k] = v
    # Ensure the project root is not importable and user site is ignored.
    scrubbed["PYTHONPATH"] = ""
    scrubbed["PYTHONNOUSERSITE"] = "1"
    return scrubbed


# --- Terminal & Python Execution ---

def run_terminal_command(command: str, cwd: str = ".", timeout_seconds: int = 30, confirmed: bool = False) -> Dict[str, Any]:
    """Execute a system terminal command (PowerShell / CMD on Windows)."""
    try:
        clean_cmd = command.strip().lower()
        is_destructive = any(bad_kw in clean_cmd for bad_kw in DESTRUCTIVE_COMMAND_KEYWORDS) or any(pat.search(command) for pat in DESTRUCTIVE_COMMAND_PATTERNS)
        if is_destructive:
            if not confirmed:
                return {
                    "success": False,
                    "requires_confirmation": True,
                    "action": "destructive_terminal_command",
                    "message": f"CRITICAL ACTION: Terminal command '{command}' contains critical system operations. Explicit user confirmation is required."
                }

        norm_cwd = os.path.abspath(os.path.expanduser(cwd))
        if not os.path.isdir(norm_cwd):
            norm_cwd = os.getcwd()

        logger.info(f"Executing terminal command: {command} in {norm_cwd}")
        process = subprocess.run(
            ["powershell", "-NoProfile", "-Command", command],
            cwd=norm_cwd,
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
            encoding="utf-8",
            errors="replace"
        )

        out_str = process.stdout.strip()
        err_str = process.stderr.strip()
        is_ok = process.returncode == 0
        return {
            "success": is_ok,
            "verified": is_ok,
            "exit_code": process.returncode,
            "error_code": None if is_ok else f"EXIT_{process.returncode}",
            "stdout": out_str,
            "stderr": err_str,
            "message": out_str if is_ok else (err_str or f"Command exited with code {process.returncode}"),
            "data": {"stdout": out_str, "stderr": err_str, "exit_code": process.returncode},
            "command": command
        }
    except subprocess.TimeoutExpired:
        logger.warning(f"Command timed out after {timeout_seconds}s: {command}")
        return {
            "success": False,
            "verified": False,
            "error": f"Command timed out after {timeout_seconds} seconds",
            "message": f"Command timed out after {timeout_seconds} seconds",
            "error_code": "TIMEOUT",
            "data": None,
            "exit_code": -1,
            "command": command
        }
    except Exception as e:
        logger.error(f"Error executing command '{command}': {e}")
        return {
            "success": False,
            "verified": False,
            "error": str(e),
            "message": str(e),
            "error_code": "EXECUTION_ERROR",
            "data": None,
            "exit_code": -1,
            "command": command
        }


def execute_python_code(code: str, timeout_seconds: int = 20) -> Dict[str, Any]:
    """Execute Python code in a restricted, isolated subprocess and return output.

    Hardening (Step 5): runs with a scrubbed environment (no API keys/tokens), Python
    isolated mode (-I: ignores env vars, user site, and does NOT put the script's dir on
    sys.path in a way that exposes the project), an empty PYTHONPATH so the FRIDAY backend
    package cannot be imported, and a jailed working directory.
    """
    temp_dir = None
    temp_file = None
    try:
        # Jail execution to a dedicated temp directory (not the project root).
        temp_dir = tempfile.mkdtemp(prefix="friday_pyexec_")
        temp_file = os.path.join(temp_dir, "snippet.py")
        with open(temp_file, "w", encoding="utf-8") as f:
            f.write(code)

        python_exe = sys.executable or "python"
        process = subprocess.run(
            [python_exe, "-I", temp_file],  # -I: isolated mode
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
            encoding="utf-8",
            errors="replace",
            cwd=temp_dir,
            env=build_scrubbed_env(),
        )

        return {
            "success": process.returncode == 0,
            "exit_code": process.returncode,
            "stdout": process.stdout.strip(),
            "stderr": process.stderr.strip(),
            "code": code
        }
    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "error": f"Python execution timed out after {timeout_seconds} seconds",
            "exit_code": -1
        }
    except Exception as e:
        logger.error(f"Error executing Python code: {e}")
        return {"success": False, "error": str(e), "exit_code": -1}
    finally:
        try:
            if temp_file and os.path.exists(temp_file):
                os.remove(temp_file)
            if temp_dir and os.path.isdir(temp_dir):
                import shutil
                shutil.rmtree(temp_dir, ignore_errors=True)
        except Exception:
            pass


# --- Git Version Control Tools ---

def git_status(repo_dir: str = ".") -> Dict[str, Any]:
    """Check Git working tree status (untracked, modified, staged files)."""
    try:
        res = run_terminal_command("git status --short --branch", cwd=repo_dir)
        return {
            "success": res.get("success", False),
            "status_output": res.get("stdout", ""),
            "repo_dir": os.path.abspath(repo_dir)
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def git_diff(repo_dir: str = ".") -> Dict[str, Any]:
    """Inspect uncommitted code diffs."""
    try:
        res = run_terminal_command("git diff", cwd=repo_dir)
        diff_text = res.get("stdout", "")
        return {
            "success": res.get("success", False),
            "diff": diff_text[:5000],
            "is_empty": len(diff_text.strip()) == 0
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def git_commit(message: str, repo_dir: str = ".") -> Dict[str, Any]:
    """Stage all changes and create a git commit."""
    try:
        clean_msg = message.replace('"', '\\"')
        add_res = run_terminal_command("git add -A", cwd=repo_dir)
        if not add_res.get("success"):
            return add_res

        commit_res = run_terminal_command(f'git commit -m "{clean_msg}"', cwd=repo_dir)
        return {
            "success": commit_res.get("success", False),
            "output": commit_res.get("stdout") or commit_res.get("stderr"),
            "message": message
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def git_log(limit: int = 5, repo_dir: str = ".") -> Dict[str, Any]:
    """Retrieve recent git commit history."""
    try:
        res = run_terminal_command(f'git log -n {limit} --oneline --decorate', cwd=repo_dir)
        return {
            "success": res.get("success", False),
            "log": res.get("stdout", "").splitlines(),
            "limit": limit
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def git_branch(repo_dir: str = ".") -> Dict[str, Any]:
    """List git branches and current branch."""
    try:
        res = run_terminal_command("git branch -a", cwd=repo_dir)
        return {
            "success": res.get("success", False),
            "branches": [b.strip() for b in res.get("stdout", "").splitlines() if b.strip()]
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


# --- Package & Environment Management ---

def install_package(package_name: str, manager: str = "pip", cwd: str = ".") -> Dict[str, Any]:
    """Install a Python or Node package using pip or npm."""
    try:
        mgr = manager.lower().strip()
        if mgr == "pip":
            python_exe = sys.executable or "python"
            cmd = f'"{python_exe}" -m pip install {package_name}'
        elif mgr == "npm":
            cmd = f'npm install {package_name}'
        else:
            return {"success": False, "error": f"Unsupported package manager: '{manager}' (use 'pip' or 'npm')"}

        res = run_terminal_command(cmd, cwd=cwd, timeout_seconds=60)
        return {
            "success": res.get("success", False),
            "package": package_name,
            "manager": mgr,
            "stdout": res.get("stdout"),
            "message": f"Successfully installed '{package_name}' via {mgr}" if res.get("success") else f"Failed to install '{package_name}'"
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


# --- Surgical Code Patching ---

def apply_code_patch(file_path: str, target_snippet: str, replacement_snippet: str) -> Dict[str, Any]:
    """
    Surgically replace a specific snippet of code in a file without rewriting the entire file.
    """
    try:
        norm_path = os.path.abspath(os.path.expanduser(file_path))
        if not os.path.isfile(norm_path):
            return {"success": False, "error": f"File not found: {file_path}"}

        with open(norm_path, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()

        if target_snippet not in content:
            return {"success": False, "error": "Target snippet was not found in the file."}

        new_content = content.replace(target_snippet, replacement_snippet, 1)

        with open(norm_path, "w", encoding="utf-8") as f:
            f.write(new_content)

        return {
            "success": True,
            "file_path": norm_path,
            "message": f"Successfully applied surgical patch to '{file_path}'"
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


# --- Project Scaffolding ---

def scaffold_project(template_type: str, target_dir: str, project_name: str) -> Dict[str, Any]:
    """
    Generate a starter project scaffold:
    - 'python_cli': Main script, requirements.txt, README.md, test file
    - 'fastapi': FastAPI server, requirements.txt, Dockerfile, README.md
    - 'react_vite': Starter web structure
    """
    try:
        base_dir = os.path.abspath(os.path.expanduser(os.path.join(target_dir, project_name)))
        os.makedirs(base_dir, exist_ok=True)

        tmpl = template_type.lower().strip()
        created_files = []

        if tmpl == "python_cli":
            files = {
                "main.py": f'"""{project_name} CLI Application"""\n\ndef main():\n    print("Hello from {project_name}!")\n\nif __name__ == "__main__":\n    main()\n',
                "requirements.txt": "pytest\nrequests\n",
                "README.md": f"# {project_name}\n\nPython CLI application generated by FRIDAY.\n",
                "test_main.py": "def test_app():\n    assert True\n"
            }
        elif tmpl == "fastapi":
            files = {
                "app.py": 'from fastapi import FastAPI\n\napp = FastAPI(title="' + project_name + '")\n\n@app.get("/")\ndef root():\n    return {"message": "Welcome to ' + project_name + '"}\n',
                "requirements.txt": "fastapi\nuvicorn\npytest\nhttpx\n",
                "README.md": f"# {project_name} API\n\nFastAPI service generated by FRIDAY.\n\nRun with: `uvicorn app:app --reload`\n"
            }
        else:
            files = {
                "README.md": f"# {project_name}\n\nProject initialized by FRIDAY.\n"
            }

        for filename, content in files.items():
            fpath = os.path.join(base_dir, filename)
            with open(fpath, "w", encoding="utf-8") as f:
                f.write(content)
            created_files.append(filename)

        return {
            "success": True,
            "project_name": project_name,
            "template": tmpl,
            "project_path": base_dir,
            "files_created": created_files,
            "message": f"Successfully scaffolded '{project_name}' ({tmpl}) in '{base_dir}'"
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def open_project_in_editor(
    directory_path: str,
    editor: str = "code",
    **kwargs
) -> Dict[str, Any]:
    """
    Open a project directory or source code file in an IDE / code editor.
    Supported editors: 'code' (VS Code), 'cursor', 'pycharm', 'subl' (Sublime), 'notepad++', 'notepad'.
    """
    try:
        norm_path = os.path.abspath(os.path.expanduser(directory_path))
        if not os.path.exists(norm_path):
            return {"success": False, "error": f"Path '{directory_path}' does not exist."}

        ed = editor.strip().lower()
        cmd = f'{ed} "{norm_path}"'
        subprocess.Popen(cmd, shell=True)
        return {
            "success": True,
            "path": norm_path,
            "editor": ed,
            "message": f"Opened '{norm_path}' in {editor}."
        }
    except Exception as e:
        logger.error(f"Error opening project in editor: {e}")
        return {"success": False, "error": str(e)}


def git_quick_action(
    action: str,
    message: Optional[str] = None,
    cwd: Optional[str] = None,
    **kwargs
) -> Dict[str, Any]:
    """
    Execute high-level everyday Git workflow actions with one call.
    Supported actions:
    - 'commit_all': stage all modified/new files and commit with message
    - 'pull': fetch and merge remote changes (git pull)
    - 'push': push committed changes to current upstream branch (git push)
    - 'sync': pull with rebase then push
    - 'stash': temporarily stash uncommitted changes (git stash)
    - 'pop_stash': apply and drop most recent stash (git stash pop)
    - 'status': short branch status
    """
    try:
        repo_dir = os.path.abspath(os.path.expanduser(cwd or "."))
        act = action.strip().lower().replace(" ", "_").replace("-", "_")

        if act in ("commit_all", "commit"):
            msg = (message or kwargs.get("commit_message", "Quick commit from FRIDAY")).replace('"', '\\"')
            add_res = run_terminal_command("git add -A", cwd=repo_dir)
            if not add_res.get("success"):
                return add_res
            commit_res = run_terminal_command(f'git commit -m "{msg}"', cwd=repo_dir)
            return {
                "success": commit_res.get("success", False),
                "action": "commit_all",
                "message": msg,
                "output": commit_res.get("stdout") or commit_res.get("stderr")
            }

        elif act == "pull":
            res = run_terminal_command("git pull", cwd=repo_dir)
            return {"success": res.get("success", False), "action": "pull", "output": res.get("stdout") or res.get("stderr")}

        elif act == "push":
            res = run_terminal_command("git push", cwd=repo_dir)
            return {"success": res.get("success", False), "action": "push", "output": res.get("stdout") or res.get("stderr")}

        elif act == "sync":
            pull_res = run_terminal_command("git pull --rebase", cwd=repo_dir)
            if not pull_res.get("success"):
                return {"success": False, "action": "sync", "error": f"Pull failed: {pull_res.get('stderr') or pull_res.get('stdout')}"}
            push_res = run_terminal_command("git push", cwd=repo_dir)
            return {
                "success": push_res.get("success", False),
                "action": "sync",
                "output": f"Pull: {pull_res.get('stdout')}\nPush: {push_res.get('stdout') or push_res.get('stderr')}"
            }

        elif act == "stash":
            res = run_terminal_command("git stash", cwd=repo_dir)
            return {"success": res.get("success", False), "action": "stash", "output": res.get("stdout")}

        elif act in ("pop_stash", "stash_pop"):
            res = run_terminal_command("git stash pop", cwd=repo_dir)
            return {"success": res.get("success", False), "action": "pop_stash", "output": res.get("stdout") or res.get("stderr")}

        elif act == "status":
            return git_status(repo_dir=repo_dir)

        else:
            return {
                "success": False,
                "error": f"Unknown git action '{action}'. Supported: 'commit_all', 'pull', 'push', 'sync', 'stash', 'pop_stash', 'status'."
            }
    except Exception as e:
        logger.error(f"Error in git_quick_action: {e}")
        return {"success": False, "error": str(e)}


def register_coding_tools(bridge: Any) -> None:
    """Register coding & execution tools into the MCP bridge."""
    bridge.register_manual_tool(
        name="run_terminal_command",
        description="Execute a terminal command or CLI script in PowerShell with standard output capture",
        input_schema={
            "type": "object",
            "properties": {
                "command": {"type": "string", "description": "The command line string to execute"},
                "cwd": {"type": "string", "description": "Working directory (defaults to current dir)"},
                "timeout_seconds": {"type": "integer", "description": "Max execution time in seconds (default: 30)"}
            },
            "required": ["command"]
        },
        handler=run_terminal_command,
        server_name="coding"
    )

    bridge.register_manual_tool(
        name="execute_python_code",
        description="Execute a snippet of Python code and capture printed stdout and return values",
        input_schema={
            "type": "object",
            "properties": {
                "code": {"type": "string", "description": "Valid Python source code to execute"},
                "timeout_seconds": {"type": "integer", "description": "Max execution time in seconds (default: 20)"}
            },
            "required": ["code"]
        },
        handler=execute_python_code,
        server_name="coding"
    )

    # Git
    bridge.register_manual_tool(
        name="git_status",
        description="Check git status (modified, staged, untracked files)",
        input_schema={
            "type": "object",
            "properties": {"repo_dir": {"type": "string", "default": "."}}
        },
        handler=git_status,
        server_name="coding"
    )

    bridge.register_manual_tool(
        name="git_diff",
        description="View uncommitted code changes / diffs in a git repository",
        input_schema={
            "type": "object",
            "properties": {"repo_dir": {"type": "string", "default": "."}}
        },
        handler=git_diff,
        server_name="coding"
    )

    bridge.register_manual_tool(
        name="git_commit",
        description="Stage all changes and create a git commit with a message",
        input_schema={
            "type": "object",
            "properties": {
                "message": {"type": "string", "description": "Git commit message"},
                "repo_dir": {"type": "string", "default": "."}
            },
            "required": ["message"]
        },
        handler=git_commit,
        server_name="coding"
    )

    bridge.register_manual_tool(
        name="git_log",
        description="Retrieve recent git commit history",
        input_schema={
            "type": "object",
            "properties": {
                "limit": {"type": "integer", "default": 5},
                "repo_dir": {"type": "string", "default": "."}
            }
        },
        handler=git_log,
        server_name="coding"
    )

    bridge.register_manual_tool(
        name="git_branch",
        description="List all git branches",
        input_schema={
            "type": "object",
            "properties": {"repo_dir": {"type": "string", "default": "."}}
        },
        handler=git_branch,
        server_name="coding"
    )

    # Package Manager
    bridge.register_manual_tool(
        name="install_package",
        description="Install a package via pip or npm (e.g. 'requests', 'axios')",
        input_schema={
            "type": "object",
            "properties": {
                "package_name": {"type": "string", "description": "Package name to install"},
                "manager": {"type": "string", "enum": ["pip", "npm"], "default": "pip"},
                "cwd": {"type": "string", "default": "."}
            },
            "required": ["package_name"]
        },
        handler=install_package,
        server_name="coding"
    )

    # Patch & Scaffold
    bridge.register_manual_tool(
        name="apply_code_patch",
        description="Surgically replace a specific snippet of code in a file",
        input_schema={
            "type": "object",
            "properties": {
                "file_path": {"type": "string", "description": "Target file to modify"},
                "target_snippet": {"type": "string", "description": "Exact existing code snippet to replace"},
                "replacement_snippet": {"type": "string", "description": "New code snippet drop-in"}
            },
            "required": ["file_path", "target_snippet", "replacement_snippet"]
        },
        handler=apply_code_patch,
        server_name="coding"
    )

    bridge.register_manual_tool(
        name="scaffold_project",
        description="Scaffold a starter project structure (python_cli, fastapi, react_vite)",
        input_schema={
            "type": "object",
            "properties": {
                "template_type": {"type": "string", "enum": ["python_cli", "fastapi", "react_vite"], "default": "python_cli"},
                "target_dir": {"type": "string", "default": "."},
                "project_name": {"type": "string", "description": "Name of the new project folder"}
            },
            "required": ["project_name"]
        },
        handler=scaffold_project,
        server_name="coding"
    )

    bridge.register_manual_tool(
        name="open_project_in_editor",
        description="Open a project directory or code file in an IDE (e.g. VS Code, Cursor, PyCharm, Sublime, Notepad++)",
        input_schema={
            "type": "object",
            "properties": {
                "directory_path": {"type": "string", "description": "Path to folder or file to open in editor"},
                "editor": {
                    "type": "string",
                    "enum": ["code", "cursor", "pycharm", "subl", "notepad++", "notepad"],
                    "default": "code",
                    "description": "Editor executable or command name (default: 'code' for VS Code)"
                }
            },
            "required": ["directory_path"]
        },
        handler=open_project_in_editor,
        server_name="coding"
    )

    bridge.register_manual_tool(
        name="git_quick_action",
        description="Execute everyday Git workflow operations (commit_all, pull, push, sync, stash, pop_stash, status)",
        input_schema={
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["commit_all", "pull", "push", "sync", "stash", "pop_stash", "status"],
                    "description": "The git action to run"
                },
                "message": {"type": "string", "description": "Commit message if action is 'commit_all'"},
                "cwd": {"type": "string", "default": ".", "description": "Repository directory"}
            },
            "required": ["action"]
        },
        handler=git_quick_action,
        server_name="coding"
    )
