"""
FRIDAY Developer & Code Execution Tools
Executes shell / PowerShell terminal commands and runs isolated Python snippets.
"""

import logging
import os
import subprocess
import sys
import tempfile
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)


def run_terminal_command(command: str, cwd: str = ".", timeout_seconds: int = 30) -> Dict[str, Any]:
    """Execute a system terminal command (PowerShell / CMD on Windows)."""
    try:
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

        return {
            "success": process.returncode == 0,
            "exit_code": process.returncode,
            "stdout": process.stdout.strip(),
            "stderr": process.stderr.strip(),
            "command": command
        }
    except subprocess.TimeoutExpired:
        logger.warning(f"Command timed out after {timeout_seconds}s: {command}")
        return {
            "success": False,
            "error": f"Command timed out after {timeout_seconds} seconds",
            "exit_code": -1,
            "command": command
        }
    except Exception as e:
        logger.error(f"Error executing command '{command}': {e}")
        return {"success": False, "error": str(e), "exit_code": -1, "command": command}


def execute_python_code(code: str, timeout_seconds: int = 20) -> Dict[str, Any]:
    """Execute Python code in an isolated subprocess and return output."""
    temp_file = None
    try:
        with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as f:
            f.write(code)
            temp_file = f.name

        python_exe = sys.executable or "python"
        process = subprocess.run(
            [python_exe, temp_file],
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
            encoding="utf-8",
            errors="replace"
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
        if temp_file and os.path.exists(temp_file):
            try:
                os.remove(temp_file)
            except Exception:
                pass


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
