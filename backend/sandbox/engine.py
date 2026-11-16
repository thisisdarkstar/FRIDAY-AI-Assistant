"""
FRIDAY Sandboxed Execution Runtime.
Provides isolated, safe subprocess execution of dynamic Python code with
automatic dependency installation, timeout enforcement, and structured I/O.
"""

import ast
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
from typing import Any, Dict, List, Optional, Set, Tuple

logger = logging.getLogger(__name__)

SANDBOX_TMP_DIR = Path("data/sandbox_tmp")
SANDBOX_TMP_DIR.mkdir(parents=True, exist_ok=True)

# Strict Package Allowlist (Item 4.2)
DEFAULT_ALLOWED_SANDBOX_PACKAGES: Set[str] = {
    # Data, Math & Computation
    "numpy", "pandas", "scipy", "sympy", "openpyxl", "xlsxwriter",
    # Web, Scraping & Templates
    "requests", "urllib3", "beautifulsoup4", "bs4", "httpx", "lxml", "jinja2",
    # Media & Document Generation
    "pillow", "pil", "pypdf", "pypdf2", "qrcode", "matplotlib", "seaborn",
    "docx", "python-docx",
    # Parsing, Dates & Utilities
    "pyyaml", "yaml", "tabulate", "regex", "rich", "dateutil", "python-dateutil",
}

MODULE_TO_PACKAGE_MAP: Dict[str, str] = {
    "bs4": "beautifulsoup4",
    "PIL": "pillow",
    "pil": "pillow",
    "yaml": "pyyaml",
    "dateutil": "python-dateutil",
    "docx": "python-docx",
    "cv2": "opencv-python",
}


class TopLevelReturnTransformer(ast.NodeTransformer):
    """
    AST transformer that converts top-level return statements into return_result(...) calls
    without modifying returns inside functions or methods (Item 4.5).
    """

    def __init__(self):
        super().__init__()
        self._function_depth = 0

    def visit_FunctionDef(self, node: ast.FunctionDef) -> ast.AST:
        self._function_depth += 1
        self.generic_visit(node)
        self._function_depth -= 1
        return node

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> ast.AST:
        self._function_depth += 1
        self.generic_visit(node)
        self._function_depth -= 1
        return node

    def visit_ClassDef(self, node: ast.ClassDef) -> ast.AST:
        self.generic_visit(node)
        return node

    def visit_Return(self, node: ast.Return) -> ast.AST:
        if self._function_depth == 0:
            val = node.value if node.value is not None else ast.Constant(value=None)
            new_node = ast.Expr(
                value=ast.Call(
                    func=ast.Name(id="return_result", ctx=ast.Load()),
                    args=[val],
                    keywords=[]
                )
            )
            return ast.copy_location(new_node, node)
        return node

    @classmethod
    def process_code(cls, code: str) -> str:
        """Parse and transform top-level returns via AST."""
        try:
            tree = ast.parse(code)
            transformer = cls()
            tree = transformer.visit(tree)
            ast.fix_missing_locations(tree)
            return ast.unparse(tree)
        except Exception as e:
            logger.debug(f"[Sandbox] AST transformation fell back to naive parser: {e}")
            lines = []
            for line in code.splitlines():
                stripped = line.strip()
                if stripped.startswith("return ") or stripped == "return":
                    indent = line[:len(line) - len(line.lstrip())]
                    expr = stripped[7:].strip() if stripped.startswith("return ") else "None"
                    lines.append(f"{indent}return_result({expr})")
                else:
                    lines.append(line)
            return "\n".join(lines)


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

    def _build_scrubbed_env(self) -> Dict[str, str]:
        """Build a secret-free, project-isolated environment for sandboxed execution."""
        try:
            from backend.tools.coding import build_scrubbed_env
            return build_scrubbed_env()
        except Exception:
            # Fallback: minimal scrub if the shared helper is unavailable.
            env = {k: v for k, v in os.environ.items()
                   if not (k.upper().endswith(("_API_KEY", "_TOKEN", "_SECRET", "_PASSWORD")))}
            env["PYTHONPATH"] = ""
            env["PYTHONNOUSERSITE"] = "1"
            return env

    def is_package_allowed(self, package_name: str) -> bool:
        """Check if package is permitted by the sandbox allowlist (Item 4.2)."""
        if os.environ.get("FRIDAY_SANDBOX_ALLOW_ANY_PACKAGE") == "1":
            return True
        clean_pkg = package_name.strip().lower()
        mapped_pkg = MODULE_TO_PACKAGE_MAP.get(clean_pkg, clean_pkg)
        if clean_pkg in DEFAULT_ALLOWED_SANDBOX_PACKAGES or mapped_pkg in DEFAULT_ALLOWED_SANDBOX_PACKAGES:
            return True
        env_allowlist = os.environ.get("FRIDAY_SANDBOX_PACKAGE_ALLOWLIST", "")
        if env_allowlist:
            custom_allowed = {p.strip().lower() for p in env_allowlist.split(",") if p.strip()}
            if clean_pkg in custom_allowed or mapped_pkg in custom_allowed:
                return True
        return False

    def _auto_install_package(self, package_name: str) -> bool:
        """Attempt to pip install a missing dependency if allowed by policy."""
        if not self.is_package_allowed(package_name):
            logger.warning(
                f"[Sandbox] Auto-install blocked for package '{package_name}': "
                f"not in approved sandbox package allowlist."
            )
            return False

        mapped_pkg = MODULE_TO_PACKAGE_MAP.get(package_name.strip().lower(), package_name)
        logger.info(f"[Sandbox] Auto-installing missing dependency: '{mapped_pkg}'...")
        try:
            cmd = [self.python_executable, "-m", "pip", "install", mapped_pkg, "--quiet"]
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            if res.returncode == 0:
                logger.info(f"[Sandbox] Successfully installed package: '{mapped_pkg}'")
                return True
            else:
                logger.warning(f"[Sandbox] Failed to install package '{mapped_pkg}': {res.stderr}")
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
        Detects missing packages and auto-heals via pip if enabled and permitted by allowlist.
        """
        start_time = time.time()
        installed = []

        # Convert top-level return statements into return_result(...) calls via AST
        processed_code = self._process_top_level_returns(code)

        # Prepare sandboxed runner wrapper with security confinement (Item 4.3)
        clean_sandbox_dir = self.sandbox_dir.as_posix()
        runner_script = f"""# -*- coding: utf-8 -*-
import sys
import json
import os
import builtins
import io
import tempfile

# Helper input arguments and result container
__input_args__ = {json.dumps(input_args or {})}
__sandbox_result__ = None

def return_result(val):
    global __sandbox_result__
    __sandbox_result__ = val

# --- Sandbox Security Confinement Guard ---
_ORIGINAL_OPEN = builtins.open
_ORIGINAL_OS_OPEN = os.open
_SANDBOX_DIR_CANONICAL = os.path.abspath(r"{clean_sandbox_dir}").lower()
_TEMP_DIR_CANONICAL = os.path.abspath(tempfile.gettempdir()).lower()

def _check_sandbox_path(path_str, is_write=False):
    try:
        norm = os.path.abspath(os.path.expanduser(os.path.expandvars(str(path_str)))).lower()
        base = os.path.basename(norm)

        # 1. Strict Exfiltration Protection: Block reading or writing .env or credentials
        if base == ".env" or base.startswith(".env.") or ".env" in base:
            raise PermissionError(f"Sandbox security violation: Access to environment file '{{base}}' is forbidden.")
        if any(sec in base for sec in ["cookie.json", "token.json", "credentials.json", "id_rsa", "id_ed25519"]):
            raise PermissionError(f"Sandbox security violation: Access to secret credential file '{{base}}' is forbidden.")

        # 2. Scoped Filesystem Boundary: Writes must remain within sandbox_dir or system temp
        if is_write:
            if not (norm.startswith(_SANDBOX_DIR_CANONICAL) or norm.startswith(_TEMP_DIR_CANONICAL)):
                raise PermissionError(f"Sandbox security violation: Write access denied outside scratch directory: '{{path_str}}'")
    except PermissionError:
        raise
    except Exception:
        pass

def _guarded_open(file, mode="r", *args, **kwargs):
    mode_str = str(mode)
    is_write = any(m in mode_str for m in ("w", "a", "x", "+"))
    if isinstance(file, (str, bytes, os.PathLike)):
        _check_sandbox_path(file, is_write=is_write)
    return _ORIGINAL_OPEN(file, mode, *args, **kwargs)

def _guarded_os_open(path, flags, *args, **kwargs):
    is_write = bool(flags & (os.O_WRONLY | os.O_RDWR | getattr(os, "O_CREAT", 0)))
    _check_sandbox_path(path, is_write=is_write)
    return _ORIGINAL_OS_OPEN(path, flags, *args, **kwargs)

builtins.open = _guarded_open
io.open = _guarded_open
os.open = _guarded_os_open

# 3. Network Policy: Block loopback / local connections to prevent internal SSRF
try:
    import socket
    _ORIGINAL_SOCKET_CONNECT = socket.socket.connect
    def _guarded_socket_connect(self, address):
        host = address[0] if isinstance(address, tuple) and len(address) > 0 else address
        host_str = str(host).lower().strip()
        if host_str in ("127.0.0.1", "localhost", "0.0.0.0", "::1", "::ffff:127.0.0.1"):
            raise PermissionError(f"Sandbox network policy violation: Connection to local service '{{host_str}}' is forbidden.")
        return _ORIGINAL_SOCKET_CONNECT(self, address)
    socket.socket.connect = _guarded_socket_connect
except Exception:
    pass

# --- User / Synthesizer Script ---
{processed_code}

if __name__ == '__main__':
    if '__sandbox_result__' in globals() and __sandbox_result__ is not None:
        try:
            res_json = json.dumps(__sandbox_result__, default=str)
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
                        [self.python_executable, "-I", str(temp_file)],
                        capture_output=True,
                        text=True,
                        timeout=timeout_seconds,
                        cwd=str(self.sandbox_dir),
                        env=self._build_scrubbed_env(),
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
                            else:
                                if not self.is_package_allowed(missing_mod):
                                    proc.stderr = (
                                        f"Package '{missing_mod}' is not in the approved sandbox package allowlist. "
                                        + proc.stderr
                                    )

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
        Safely execute an exported function from a Python file in a sandboxed subprocess (Item 4.1).
        """
        norm_path = Path(file_path).resolve().as_posix()
        dir_path = Path(file_path).resolve().parent.as_posix()
        caller_code = f"""import importlib.util
import inspect
import asyncio
import json
import sys

if "{dir_path}" not in sys.path:
    sys.path.insert(0, "{dir_path}")

spec = importlib.util.spec_from_file_location("dynamic_mod", "{norm_path}")
if not spec or not spec.loader:
    raise ImportError("Could not load spec for dynamic module from {norm_path}")
mod = importlib.util.module_from_spec(spec)
sys.modules["dynamic_mod"] = mod
spec.loader.exec_module(mod)

fn = getattr(mod, "{function_name}")
kwargs = {json.dumps(kwargs)}
if inspect.iscoroutinefunction(fn):
    res = asyncio.run(fn(**kwargs))
else:
    res = fn(**kwargs)
return res
"""
        return self.run_code(caller_code, timeout_seconds=timeout_seconds)

    @staticmethod
    def _process_top_level_returns(code: str) -> str:
        """Replace module-level return statements with return_result(...) using AST (Item 4.5)."""
        return TopLevelReturnTransformer.process_code(code)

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
