"""
FRIDAY Sandboxed Execution Runtime.
Provides isolated, safe subprocess execution of dynamic Python code with
automatic dependency installation, timeout enforcement, and structured I/O.
"""

import asyncio
import json
import logging
import os
import re
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

SANDBOX_TMP_DIR = Path("data/sandbox_tmp")
SANDBOX_TMP_DIR.mkdir(parents=True, exist_ok=True)


@dataclass
class SandboxExecutionResult:
    """Represents the output and status of a sandboxed execution."""
    success: bool
    stdout: str = ""
    stderr: str = ""
    returncode: int = 0
    output_data: Optional[Any] = None
    error_message: Optional[str] = None
    duration_ms: int = 0
    installed_packages: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "success": self.success,
            "stdout": self.stdout,
            "stderr": self.stderr,
            "returncode": self.returncode,
            "output_data": self.output_data,
            "error_message": self.error_message,
            "duration_ms": self.duration_ms,
            "installed_packages": self.installed_packages
        }


class SandboxRuntime:
    """
    Subprocess-isolated Python sandbox with auto-dependency healing and timeout management.
    """

    def __init__(self, sandbox_dir: Path = SANDBOX_TMP_DIR):
        self.sandbox_dir = sandbox_dir.resolve()
        self.sandbox_dir.mkdir(parents=True, exist_ok=True)
        self.python_executable = sys.executable

    def _auto_install_package(self, package_name: str) -> bool:
        """Attempt to pip install a missing dependency."""
        logger.info(f"[Sandbox] Auto-installing missing dependency: '{package_name}'...")
        try:
            cmd = [self.python_executable, "-m", "pip", "install", package_name, "--quiet"]
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            if res.returncode == 0:
                logger.info(f"[Sandbox] Successfully installed package: '{package_name}'")
                return True
            else:
                logger.warning(f"[Sandbox] Failed to install package '{package_name}': {res.stderr}")
                return False
        except Exception as e:
            logger.error(f"[Sandbox] Error running pip install: {e}")
            return False

    def run_code(
        self,
        code: str,
        input_args: Optional[Dict[str, Any]] = None,
        timeout_seconds: int = 25,
        auto_install_deps: bool = True
    ) -> SandboxExecutionResult:
        """
        Execute arbitrary Python code inside an isolated temporary file.
        Detects missing packages and auto-heals via pip if enabled.
        """
        start_time = time.time()
        installed = []

        # Convert top-level return statements into return_result(...) calls
        processed_code = self._process_top_level_returns(code)

        # Prepare sandboxed runner wrapper
        runner_script = f"""# -*- coding: utf-8 -*-
import sys
import json
import os

# Helper input arguments and result container
__input_args__ = {json.dumps(input_args or {})}
__sandbox_result__ = None

def return_result(val):
    global __sandbox_result__
    __sandbox_result__ = val

# --- User / Synthesizer Script ---
{processed_code}

if __name__ == '__main__':
    if '__sandbox_result__' in globals() and __sandbox_result__ is not None:
        try:
            res_json = json.dumps(__sandbox_result__)
            print("\\n__SANDBOX_RESULT_START__\\n" + res_json + "\\n__SANDBOX_RESULT_END__")
        except Exception as _json_err:
            err_json = json.dumps({{"error": str(_json_err)}})
            print("\\n__SANDBOX_RESULT_START__\\n" + err_json + "\\n__SANDBOX_RESULT_END__")
"""

        # Write to temporary sandbox file (absolute path)
        temp_file = (self.sandbox_dir / f"sandbox_run_{int(time.time() * 1000)}.py").resolve()
        try:
            with open(temp_file, "w", encoding="utf-8") as f:
                f.write(runner_script)

            for attempt in range(2):  # 1 initial run + 1 retry if dependency was auto-installed
                try:
                    proc = subprocess.run(
                        [self.python_executable, str(temp_file)],
                        capture_output=True,
                        text=True,
                        timeout=timeout_seconds,
                        cwd=str(self.sandbox_dir)
                    )

                    duration_ms = int((time.time() - start_time) * 1000)

                    # Check for missing module error
                    if proc.returncode != 0 and auto_install_deps and attempt == 0:
                        missing_mod_match = re.search(r"ModuleNotFoundError: No module named ['\"]([^'\"]+)['\"]", proc.stderr)
                        if missing_mod_match:
                            missing_mod = missing_mod_match.group(1).split(".")[0]
                            if self._auto_install_package(missing_mod):
                                installed.append(missing_mod)
                                continue  # Retry execution after installation

                    # Parse output
                    stdout_clean = proc.stdout
                    output_data = None
                    if "__SANDBOX_RESULT_START__" in stdout_clean and "__SANDBOX_RESULT_END__" in stdout_clean:
                        parts = stdout_clean.split("__SANDBOX_RESULT_START__")
                        stdout_clean = parts[0].strip()
                        raw_json = parts[1].split("__SANDBOX_RESULT_END__")[0].strip()
                        try:
                            output_data = json.loads(raw_json)
                        except Exception:
                            output_data = raw_json

                    return SandboxExecutionResult(
                        success=(proc.returncode == 0),
                        stdout=stdout_clean.strip(),
                        stderr=proc.stderr.strip(),
                        returncode=proc.returncode,
                        output_data=output_data,
                        error_message=proc.stderr.strip() if proc.returncode != 0 else None,
                        duration_ms=duration_ms,
                        installed_packages=installed
                    )

                except subprocess.TimeoutExpired:
                    duration_ms = int((time.time() - start_time) * 1000)
                    return SandboxExecutionResult(
                        success=False,
                        returncode=-1,
                        error_message=f"Sandbox execution timed out after {timeout_seconds} seconds.",
                        duration_ms=duration_ms,
                        installed_packages=installed
                    )

        finally:
            # Clean up temp runner script
            if temp_file.exists():
                try:
                    temp_file.unlink()
                except Exception:
                    pass

        return SandboxExecutionResult(success=False, error_message="Unknown sandbox execution failure.")

    def run_function(
        self,
        file_path: Path,
        function_name: str,
        kwargs: Dict[str, Any],
        timeout_seconds: int = 20
    ) -> SandboxExecutionResult:
        """
        Safely execute an exported function from a Python file in a sandboxed subprocess.
        """
        caller_code = f"""import importlib.util
import json
import sys

spec = importlib.util.spec_from_file_location("dynamic_mod", r"{file_path}")
mod = importlib.util.module_from_spec(spec)
sys.modules["dynamic_mod"] = mod
spec.loader.exec_module(mod)

fn = getattr(mod, "{function_name}")
kwargs = {json.dumps(kwargs)}
res = fn(**kwargs)
return res
"""
        return self.run_code(caller_code, timeout_seconds=timeout_seconds)

    @staticmethod
    def _process_top_level_returns(code: str) -> str:
        """Replace unindented top-level return statements with return_result(...)"""
        lines = []
        for line in code.splitlines():
            if line.startswith("return "):
                expr = line[7:].strip()
                lines.append(f"return_result({expr})")
            elif line == "return":
                lines.append("return_result(None)")
            else:
                lines.append(line)
        return "\n".join(lines)

    async def run_code_async(
        self,
        code: str,
        timeout_seconds: int = 30,
        auto_install_deps: bool = True
    ) -> SandboxExecutionResult:
        """Asynchronously execute Python code in a sandboxed subprocess via worker thread."""
        return await asyncio.to_thread(
            self.run_code,
            code=code,
            timeout_seconds=timeout_seconds,
            auto_install_deps=auto_install_deps
        )

    async def run_function_async(
        self,
        file_path: Path,
        function_name: str,
        kwargs: Dict[str, Any],
        timeout_seconds: int = 20
    ) -> SandboxExecutionResult:
        """Asynchronously execute a dynamically synthesized tool function in a sandboxed subprocess."""
        return await asyncio.to_thread(
            self.run_function,
            file_path=file_path,
            function_name=function_name,
            kwargs=kwargs,
            timeout_seconds=timeout_seconds
        )

    @staticmethod
    def _indent_code(code: str, spaces: int = 4) -> str:
        """Indent lines of code by given number of spaces."""
        prefix = " " * spaces
        return "\n".join(prefix + line if line.strip() else line for line in code.splitlines())


# Global sandbox runtime instance
sandbox_runtime = SandboxRuntime()
