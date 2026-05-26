"""
Code Tools - write and execute code files for the FRIDAY coding agent.

Interpreted (run directly): python, javascript, batch, powershell, go, ruby, php, perl, r, typescript
Compiled (compile then run): c, cpp, csharp, java, rust
Generate-only (no execution): assembly, html, css, swift, kotlin
"""

import os
import re
import shutil
import sys
import logging
import subprocess
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

# Language definitions - single source of truth shared with coding_agent.py
SUPPORTED_LANGUAGES: frozenset = frozenset([
    # Web / scripting
    "python", "javascript", "js", "typescript", "ts",
    "html", "css", "batch", "bat", "powershell", "ps1",
    "ruby", "rb", "php", "perl", "pl", "r",
    # Systems / compiled
    "c", "cpp", "c++", "csharp", "c#", "cs", "java", "go", "golang", "rust",
    # Other
    "assembly", "asm", "swift", "kotlin",
])

LANGUAGE_NORMALISE: dict = {
    "js":     "javascript",
    "ts":     "typescript",
    "bat":    "batch",
    "cmd":    "batch",
    "ps1":    "powershell",
    "c++":    "cpp",
    "c#":     "csharp",
    "cs":     "csharp",
    "golang": "go",
    "rb":     "ruby",
    "pl":     "perl",
    "asm":    "assembly",
}

# Languages that are generated and saved but not executed (no runtime available
# in a general cross-platform subprocess context).
GENERATE_ONLY_LANGUAGES: frozenset = frozenset([
    "assembly", "html", "css", "swift", "kotlin",
])

CODE_TEMPLATES = {
    "python":     '#!/usr/bin/env python3\n"""\\n{description}\\n"""\n\n',
    "javascript": "// {description}\n\n",
    "batch":      "@echo off\nREM {description}\n\n",
    "powershell": "# {description}\n\n",
    "c":          "// {description}\n#include <stdio.h>\n\n",
    "cpp":        "// {description}\n#include <iostream>\nusing namespace std;\n\n",
    "java":       "// {description}\n\n",
    "csharp":     "// {description}\nusing System;\n\n",
    "go":         "// {description}\npackage main\n\nimport \"fmt\"\n\n",
    "rust":       "// {description}\n\n",
}

# ---------------------------------------------------------------------------
# Internal helpers - interpreted languages
# ---------------------------------------------------------------------------

_LANG_CMD: Dict[str, tuple] = {
    "python":     (lambda f: [sys.executable, f],                                           ".py"),
    "javascript": (lambda f: ["node", f],                                                   ".js"),
    "batch":      (lambda f: [f],                                                            ".bat"),
    "powershell": (lambda f: ["powershell", "-ExecutionPolicy", "Bypass", "-File", f],      ".ps1"),
    "go":         (lambda f: ["go", "run", f],                                              ".go"),
    "ruby":       (lambda f: ["ruby", f],                                                   ".rb"),
    "php":        (lambda f: ["php", f],                                                    ".php"),
    "perl":       (lambda f: ["perl", f],                                                   ".pl"),
    "r":          (lambda f: ["Rscript", f],                                                ".r"),
    "typescript": (lambda f: ["ts-node", f],                                                ".ts"),
}


def _run_subprocess(language: str, code: str, timeout: int = 30) -> Dict[str, Any]:
    """Write code to a temp file, run it, return standardised result dict."""
    lang_cfg = _LANG_CMD.get(language)
    if lang_cfg is None:
        return {"success": False, "error": f"Unsupported language for direct execution: {language}"}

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
# Internal helpers - compiled languages
# ---------------------------------------------------------------------------

def _run_java(code: str, timeout: int = 30) -> Dict[str, Any]:
    """Compile and run Java code. The public class name drives the filename."""
    javac = shutil.which("javac")
    java_bin = shutil.which("java")
    if not javac or not java_bin:
        return {"success": False, "error": "Java JDK (javac + java) not found on PATH"}

    m = re.search(r'\bpublic\s+class\s+(\w+)', code)
    class_name = m.group(1) if m else "Main"

    tmp_dir = tempfile.mkdtemp()
    src_file = os.path.join(tmp_dir, f"{class_name}.java")
    try:
        with open(src_file, "w", encoding="utf-8") as f:
            f.write(code)

        compile_result = subprocess.run(
            [javac, src_file], capture_output=True, text=True, timeout=timeout, cwd=tmp_dir
        )
        if compile_result.returncode != 0:
            return {"success": False, "error": compile_result.stderr or compile_result.stdout, "output": ""}

        run_result = subprocess.run(
            [java_bin, "-cp", tmp_dir, class_name],
            capture_output=True, text=True, timeout=timeout,
        )
        return {
            "success": run_result.returncode == 0,
            "output": run_result.stdout,
            "error": run_result.stderr or None,
            "returncode": run_result.returncode,
        }
    except FileNotFoundError as e:
        return {"success": False, "error": f"Runtime not found: {e}"}
    except subprocess.TimeoutExpired:
        return {"success": False, "error": f"Execution timed out ({timeout}s)"}
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def _compile_and_run(language: str, code: str, timeout: int = 30) -> Dict[str, Any]:
    """Compile to a binary, run it, clean up temp files."""
    if language == "java":
        return _run_java(code, timeout)

    cfg = {
        "c":      (".c",   lambda s, o: [shutil.which("gcc") or "gcc",   s, "-o", o]),
        "cpp":    (".cpp", lambda s, o: [shutil.which("g++") or "g++",   s, "-o", o]),
        "csharp": (".cs",  lambda s, o: [shutil.which("mcs") or shutil.which("csc") or "csc", f"/out:{o}", s]),
        "rust":   (".rs",  lambda s, o: [shutil.which("rustc") or "rustc", s, "-o", o]),
    }.get(language)

    if cfg is None:
        return {"success": False, "error": f"No compiler configured for: {language}"}

    suffix, make_cmd = cfg
    ext = ".exe" if sys.platform == "win32" else ""

    with tempfile.NamedTemporaryFile(mode="w", suffix=suffix, delete=False, encoding="utf-8") as f:
        f.write(code)
        temp_src = f.name

    out_bin = temp_src.replace(suffix, ext) + ("" if ext else "_out")

    try:
        compile_proc = subprocess.run(
            make_cmd(temp_src, out_bin),
            capture_output=True, text=True, timeout=timeout,
        )
        if compile_proc.returncode != 0:
            err = compile_proc.stderr or compile_proc.stdout or "Compile error"
            return {"success": False, "error": err, "output": ""}

        run_proc = subprocess.run(
            [out_bin], capture_output=True, text=True, timeout=timeout,
        )
        return {
            "success": run_proc.returncode == 0,
            "output": run_proc.stdout,
            "error": run_proc.stderr or None,
            "returncode": run_proc.returncode,
        }
    except FileNotFoundError as e:
        return {"success": False, "error": f"Compiler not found: {e}"}
    except subprocess.TimeoutExpired:
        return {"success": False, "error": f"Execution timed out ({timeout}s)"}
    except Exception as e:
        return {"success": False, "error": str(e)}
    finally:
        for p in (temp_src, out_bin):
            try:
                os.remove(p)
            except OSError:
                pass


_COMPILED_LANGUAGES = frozenset(["c", "cpp", "csharp", "java", "rust"])


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def execute_code(code: str, language: str = "python", timeout: int = 30) -> Dict[str, Any]:
    """Execute code and return a result dict with success/output/error/returncode."""
    lang = LANGUAGE_NORMALISE.get(language.lower(), language.lower())

    if lang in GENERATE_ONLY_LANGUAGES:
        return {"success": True, "output": f"(generate-only - {lang} code saved, run externally)"}

    if lang in _COMPILED_LANGUAGES:
        return _compile_and_run(lang, code, timeout=timeout)

    return _run_subprocess(lang, code, timeout=timeout)


def create_code_file(
    filename: str,
    content: str = None,
    template: str = None,
    description: str = "",
) -> Dict[str, Any]:
    """Write generated code to ~/Desktop/Friday_Code/. Adds counter suffix on collision."""
    try:
        # Strip accidental Markdown backtick wrapping that LLMs sometimes add to filenames
        filename = filename.strip().strip("`").strip()

        if template and template in CODE_TEMPLATES:
            content = CODE_TEMPLATES[template].format(description=description or "Generated code")

        if not content:
            content = CODE_TEMPLATES["python"].format(description=description or "Generated code")

        save_dir = Path(os.path.expanduser("~/Desktop/Friday_Code"))
        save_dir.mkdir(parents=True, exist_ok=True)

        # Add extension if filename has none
        if "." not in filename:
            filename += ".py"

        # Collision protection - append _2, _3, ... if file already exists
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


# ---------------------------------------------------------------------------
# Sandbox execution
# ---------------------------------------------------------------------------

@dataclass
class SandboxConfig:
    """Resource limits for sandboxed code execution."""
    timeout: int = 30
    max_output_chars: int = 100_000
    max_files: int = 50
    cleanup: bool = True
    restricted_path: bool = True


_SANDBOX_COUNTER = 0
_SANDBOXES: list[str] = []


def run_in_sandbox(
    code: str,
    language: str = "python",
    config: SandboxConfig | None = None,
) -> Dict[str, Any]:
    """Execute code in an isolated temp directory with resource limits."""
    global _SANDBOX_COUNTER
    cfg = config or SandboxConfig()

    _SANDBOX_COUNTER += 1
    sandbox_dir = Path(tempfile.mkdtemp(prefix=f"friday_sandbox_{_SANDBOX_COUNTER}_"))
    _SANDBOXES.append(str(sandbox_dir))

    original_cwd = os.getcwd()
    original_path = os.environ.get("PATH", "")

    try:
        os.chdir(str(sandbox_dir))

        if cfg.restricted_path:
            safe_paths = [
                r"C:\Windows\system32",
                r"C:\Windows",
                r"C:\Program Files\Python313",
                r"C:\Program Files\Python313\Scripts",
            ]
            os.environ["PATH"] = ";".join(p for p in safe_paths if os.path.isdir(p))

        # Also set TEMP/TMP to point inside sandbox
        os.environ["TEMP"] = str(sandbox_dir)
        os.environ["TMP"] = str(sandbox_dir)

        result = execute_code(code, language, timeout=cfg.timeout)

        # Truncate output if too large
        if result.get("output") and len(result["output"]) > cfg.max_output_chars:
            result["output"] = result["output"][:cfg.max_output_chars] + "\n... (truncated)"
        if result.get("error") and len(result["error"]) > cfg.max_output_chars:
            result["error"] = result["error"][:cfg.max_output_chars] + "\n... (truncated)"

        result["sandbox_dir"] = str(sandbox_dir)
        return result

    finally:
        os.chdir(original_cwd)
        os.environ["PATH"] = original_path

        if cfg.cleanup:
            try:
                shutil.rmtree(sandbox_dir, ignore_errors=True)
                _SANDBOXES[:] = [d for d in _SANDBOXES if d != str(sandbox_dir)]
            except OSError:
                pass


def cleanup_all_sandboxes() -> int:
    """Remove all sandbox directories. Returns count cleaned."""
    count = 0
    for d in list(_SANDBOXES):
        try:
            shutil.rmtree(d, ignore_errors=True)
            count += 1
        except OSError:
            pass
    _SANDBOXES.clear()
    return count
