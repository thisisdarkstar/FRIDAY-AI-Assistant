"""
FRIDAY Autonomous Self-Healing Tool Synthesizer.
Synthesizes new Python tools on-the-fly, dry-runs them in the SandboxRuntime,
iteratively diagnoses and heals runtime failures, and registers validated tools
into the live MCP bridge.
"""

import ast
import importlib.util
import inspect
import json
import logging
import os
import re
import sys
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

from backend.sandbox.engine import sandbox_runtime, SandboxExecutionResult
from backend.tools.mcp_bridge import mcp_bridge

logger = logging.getLogger(__name__)

SKILLS_DIR = Path("data/skills")
SKILLS_DIR.mkdir(parents=True, exist_ok=True)
SKILLS_MANIFEST = SKILLS_DIR / "skills_manifest.json"


class SelfHealingToolSynthesizer:
    """
    Synthesizes, tests, self-heals, and registers Python tools dynamically.
    Executes all synthesized tools permanently via sandbox subprocess (Item 4.1).
    """

    def __init__(self, skills_dir: Path = SKILLS_DIR):
        self.skills_dir = skills_dir.resolve()
        self.skills_dir.mkdir(parents=True, exist_ok=True)
        self.manifest_path = self.skills_dir / "skills_manifest.json"
        self.active_dynamic_tools: Dict[str, Dict[str, Any]] = {}
        self._load_persisted_manifest()

    def _load_persisted_manifest(self) -> None:
        """Load manifest and register all previously saved skills with path resilience (Item 4.6)."""
        if not self.manifest_path.exists():
            return
        try:
            with open(self.manifest_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                for tool_name, meta in data.items():
                    raw_path = meta.get("file_path", "")
                    # Relocation resilience: try relative to current skills_dir first
                    candidate = self.skills_dir / Path(raw_path).name
                    if candidate.exists():
                        file_path = candidate
                    else:
                        file_path = Path(raw_path)
                        if not file_path.exists():
                            file_path = (self.skills_dir / raw_path).resolve()

                    if file_path.exists():
                        self._register_skill_from_file(
                            file_path=file_path,
                            tool_name=tool_name,
                            description=meta.get("description", ""),
                            status=meta.get("status", "approved"),
                            verified_runs=meta.get("verified_runs", 1),
                            required_verified_runs=meta.get("required_verified_runs", 1),
                            approved_by_user=meta.get("approved_by_user", True)
                        )
        except Exception as e:
            logger.error(f"[SelfHealing] Error loading skills manifest: {e}")

    def _save_manifest(self) -> None:
        """Save active dynamic tools metadata to manifest with resilient paths (Item 4.6)."""
        try:
            manifest_data = {}
            for name, meta in self.active_dynamic_tools.items():
                file_path_obj = Path(meta["file_path"])
                manifest_data[name] = {
                    "name": meta["name"],
                    "description": meta["description"],
                    "file_path": file_path_obj.name,
                    "status": meta.get("status", "probationary"),
                    "verified_runs": meta.get("verified_runs", 0),
                    "required_verified_runs": meta.get("required_verified_runs", 1),
                    "approved_by_user": meta.get("approved_by_user", False),
                    "created_at": meta.get("created_at"),
                    "last_used_at": meta.get("last_used_at")
                }
            with open(self.manifest_path, "w", encoding="utf-8") as f:
                json.dump(manifest_data, f, indent=2)
        except Exception as e:
            logger.error(f"[SelfHealing] Error saving skills manifest: {e}")

    def is_tool_probationary(self, tool_name: str) -> bool:
        """Check if tool is in probationary status and requires user approval (Item 4.4)."""
        meta = self.active_dynamic_tools.get(tool_name)
        if not meta:
            return False
        if meta.get("approved_by_user"):
            return False
        if meta.get("status") != "probationary":
            return False
        return meta.get("verified_runs", 0) < meta.get("required_verified_runs", 1)

    def approve_tool(self, tool_name: str) -> bool:
        """Approve a probationary tool for unconstrained production use (Item 4.4)."""
        meta = self.active_dynamic_tools.get(tool_name)
        if not meta:
            return False
        meta["approved_by_user"] = True
        meta["status"] = "approved"
        self._save_manifest()
        logger.info(f"[SelfHealing] Tool '{tool_name}' explicitly approved by user.")
        return True

    def reject_tool(self, tool_name: str) -> bool:
        """Reject and unregister a dynamic tool."""
        meta = self.active_dynamic_tools.pop(tool_name, None)
        if not meta:
            return False
        if tool_name in mcp_bridge.tools:
            del mcp_bridge.tools[tool_name]
        try:
            file_path = Path(meta["file_path"])
            if file_path.exists():
                file_path.unlink()
        except Exception:
            pass
        self._save_manifest()
        logger.info(f"[SelfHealing] Tool '{tool_name}' rejected and removed.")
        return True

    def record_tool_run(self, tool_name: str, verified: bool = True) -> None:
        """Record tool execution outcome and promote from probation if verified threshold reached (Item 4.4)."""
        import datetime
        meta = self.active_dynamic_tools.get(tool_name)
        if not meta:
            return
        meta["last_used_at"] = datetime.datetime.now().isoformat()
        if verified:
            meta["verified_runs"] = meta.get("verified_runs", 0) + 1
            if meta.get("status") == "probationary" and meta["verified_runs"] >= meta.get("required_verified_runs", 1):
                meta["status"] = "approved"
                meta["approved_by_user"] = True
                logger.info(f"[SelfHealing] Tool '{tool_name}' graduated from probation to approved after {meta['verified_runs']} verified runs!")
        self._save_manifest()

    async def synthesize_and_heal_tool(
        self,
        tool_name: str,
        description: str,
        task_instructions: str,
        example_input: Optional[Dict[str, Any]] = None,
        max_attempts: int = 3,
        initial_status: str = "probationary",
        required_verified_runs: int = 1
    ) -> Dict[str, Any]:
        """
        Main autonomous synthesis & self-healing loop:
        1. Drafts tool code and test harness via LLM.
        2. Executes in isolated sandbox subprocess.
        3. If errors occur, feeds traceback back to LLM to self-heal.
        4. Activates and registers in live MCP bridge with probationary gating once green.
        """
        from backend.agent.core import friday_agent
        import time

        clean_name = re.sub(r'[^a-zA-Z0-9_]+', '_', tool_name).strip('_').lower()
        if not clean_name:
            clean_name = "dynamic_tool"

        logger.info(f"[SelfHealing] Synthesizing dynamic tool '{clean_name}'...")

        generation_system_prompt = """You are the FRIDAY Autonomous Tool Synthesizer.
Generate a production-grade, standalone Python tool for the requested task.
RULES:
1. Define a single primary function named exactly as requested.
2. Include comprehensive docstrings and type annotations for all parameters.
3. Return a dict with `{"success": True, ...}` on completion or `{"success": False, "error": ...}` on failure.
4. Catch all internal exceptions and handle edge cases gracefully.
5. You may import standard library modules or common packages (e.g. requests, beautifulsoup4, pandas, numpy, qrcode, pillow, pypdf).
6. Output ONLY executable Python code inside a ```python ``` block. No conversational filler."""

        user_prompt = f"""Tool Name: {clean_name}
Description: {description}
Task Instructions & Requirements:
{task_instructions}

Example Input Arguments (JSON):
{json.dumps(example_input or {}, indent=2)}

Please write the complete Python tool file."""

        current_code = await friday_agent.raw_completion(generation_system_prompt, user_prompt, temperature=0.1)
        current_code = self._extract_python_code(current_code)

        # Self-Healing Iteration Loop
        attempts_log = []
        for attempt in range(1, max_attempts + 1):
            logger.info(f"[SelfHealing] Test run attempt {attempt}/{max_attempts} for '{clean_name}'...")

            # Prepare test harness execution
            test_harness = f"""{current_code}

# --- Sandbox Verification Test ---
test_kwargs = {json.dumps(example_input or {})}
try:
    fn = globals().get("{clean_name}")
    if not fn or not callable(fn):
        raise ValueError("Function '{clean_name}' was not defined in the code.")
    
    # Execute with test arguments
    test_res = fn(**test_kwargs)
    return_result({{"test_success": True, "result": test_res}})
except Exception as e:
    import traceback
    traceback.print_exc(file=sys.stderr)
    return_result({{"test_success": False, "error": str(e)}})
"""

            exec_res: SandboxExecutionResult = sandbox_runtime.run_code(
                test_harness,
                timeout_seconds=20,
                auto_install_deps=True
            )

            attempts_log.append({
                "attempt": attempt,
                "success": exec_res.success,
                "stderr": exec_res.stderr,
                "output": exec_res.output_data
            })

            # Check if execution passed cleanly
            if exec_res.success and isinstance(exec_res.output_data, dict) and exec_res.output_data.get("test_success"):
                logger.info(f"[SelfHealing] Tool '{clean_name}' PASSED verification on attempt {attempt}!")
                
                # Persist tool
                file_path = self.skills_dir / f"{clean_name}.py"
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(f'"""\nAutonomous Healed Tool: {clean_name}\nDescription: {description}\n"""\n\n')
                    f.write(current_code)

                # Register in live MCP bridge via subprocess sandbox proxy (Item 4.1 & 4.4)
                reg_info = self._register_skill_from_file(
                    file_path=file_path,
                    tool_name=clean_name,
                    description=description,
                    status=initial_status,
                    verified_runs=0,
                    required_verified_runs=required_verified_runs,
                    approved_by_user=False
                )
                self._save_manifest()

                return {
                    "success": True,
                    "tool_name": clean_name,
                    "file_path": str(file_path),
                    "attempts_taken": attempt,
                    "status": initial_status,
                    "test_output": exec_res.output_data.get("result"),
                    "schema": reg_info.get("schema") if reg_info else {},
                    "message": f"Successfully synthesized, tested in sandbox, and registered '{clean_name}' (status: {initial_status}) into FRIDAY!"
                }

            # Healing Step: Diagnose traceback and ask LLM to rewrite the code
            error_details = exec_res.stderr or exec_res.error_message or "Function returned invalid or non-dictionary result."
            logger.warning(f"[SelfHealing] Attempt {attempt} failed: {error_details[:180]}")

            if attempt < max_attempts:
                heal_prompt = f"""The previous implementation of '{clean_name}' failed in the sandbox test runner.

Broken Python Code:
```python
{current_code}
```

Error / Traceback from Sandbox:
```
{error_details}
```

Task Requirements:
{task_instructions}

Please diagnose the root cause of the error, fix the bug, and provide the updated, corrected Python code inside a ```python ``` block."""

                healed_res = await friday_agent.raw_completion(generation_system_prompt, heal_prompt, temperature=0.1)
                current_code = self._extract_python_code(healed_res)

        return {
            "success": False,
            "tool_name": clean_name,
            "error": f"Tool '{clean_name}' could not be healed after {max_attempts} sandbox attempts.",
            "last_error": error_details,
            "attempts_log": attempts_log
        }

    @staticmethod
    def _extract_tool_metadata_from_file(
        file_path: Path,
        tool_name: str,
        fallback_description: str = ""
    ) -> Tuple[str, Dict[str, Any]]:
        """Extract docstring and JSON input schema from a Python file using AST without importing it (Item 4.1)."""
        try:
            content = file_path.read_text(encoding="utf-8")
            tree = ast.parse(content)

            target_fn = None
            for node in tree.body:
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == tool_name:
                    target_fn = node
                    break

            if not target_fn:
                doc = fallback_description or f"Dynamically synthesized tool: {tool_name}"
                return doc, {"type": "object", "properties": {}, "required": []}

            doc = ast.get_docstring(target_fn) or fallback_description or f"Dynamically synthesized tool: {tool_name}"

            properties = {}
            required = []

            args = target_fn.args.args
            defaults = target_fn.args.defaults
            num_defaults = len(defaults)
            num_args = len(args)
            defaults_offset = num_args - num_defaults

            for idx, arg in enumerate(args):
                p_name = arg.arg
                if p_name in ("self", "cls"):
                    continue

                p_type = "string"
                if arg.annotation:
                    anno_str = ast.unparse(arg.annotation).lower()
                    if "int" in anno_str:
                        p_type = "integer"
                    elif "float" in anno_str:
                        p_type = "number"
                    elif "bool" in anno_str:
                        p_type = "boolean"
                    elif "dict" in anno_str:
                        p_type = "object"
                    elif "list" in anno_str:
                        p_type = "array"

                properties[p_name] = {
                    "type": p_type,
                    "description": f"Parameter {p_name}"
                }

                if idx < defaults_offset:
                    required.append(p_name)

            schema = {
                "type": "object",
                "properties": properties,
                "required": required
            }
            return doc, schema
        except Exception as e:
            logger.error(f"[SelfHealing] Failed to extract AST metadata from {file_path}: {e}")
            doc = fallback_description or f"Dynamically synthesized tool: {tool_name}"
            return doc, {"type": "object", "properties": {}, "required": []}

    def _register_skill_from_file(
        self,
        file_path: Path,
        tool_name: str,
        description: str = "",
        status: str = "probationary",
        verified_runs: int = 0,
        required_verified_runs: int = 1,
        approved_by_user: bool = False
    ) -> Optional[Dict[str, Any]]:
        """Register a validated tool file into mcp_bridge via sandbox subprocess proxy (Item 4.1)."""
        try:
            doc, schema = self._extract_tool_metadata_from_file(file_path, tool_name, fallback_description=description)
            resolved_file_path = file_path.resolve()

            # Item 4.1: Dynamic tools execute permanently through sandbox subprocess
            async def sandboxed_tool_proxy(**kwargs) -> Dict[str, Any]:
                logger.info(f"[SandboxProxy] Running synthesized tool '{tool_name}' in subprocess sandbox...")
                exec_res = await sandbox_runtime.run_function_async(
                    file_path=resolved_file_path,
                    function_name=tool_name,
                    kwargs=kwargs,
                    timeout_seconds=30
                )

                if not exec_res.success:
                    err_msg = exec_res.error_message or exec_res.stderr or f"Tool '{tool_name}' failed in sandbox."
                    logger.warning(f"[SandboxProxy] Tool '{tool_name}' failed: {err_msg}")
                    return {
                        "success": False,
                        "verified": False,
                        "error": err_msg,
                        "stderr": exec_res.stderr
                    }

                output = exec_res.output_data
                if isinstance(output, dict):
                    if "verified" not in output:
                        output["verified"] = output.get("success", True)
                    if output.get("verified", False):
                        self.record_tool_run(tool_name, verified=True)
                    return output

                res_dict = {
                    "success": True,
                    "verified": True,
                    "result": output,
                    "stdout": exec_res.stdout
                }
                self.record_tool_run(tool_name, verified=True)
                return res_dict

            mcp_bridge.register_manual_tool(
                name=tool_name,
                description=doc,
                input_schema=schema,
                handler=sandboxed_tool_proxy,
                server_name="sandboxed_skills"
            )

            import datetime
            self.active_dynamic_tools[tool_name] = {
                "name": tool_name,
                "description": doc,
                "file_path": str(resolved_file_path),
                "schema": schema,
                "status": status,
                "verified_runs": verified_runs,
                "required_verified_runs": required_verified_runs,
                "approved_by_user": approved_by_user,
                "created_at": datetime.datetime.now().isoformat(),
                "last_used_at": None
            }

            logger.info(f"[SelfHealing] Registered sandboxed tool '{tool_name}' (status: {status}) into MCP bridge.")
            return {"tool_name": tool_name, "schema": schema, "status": status}
        except Exception as e:
            logger.error(f"[SelfHealing] Failed to register skill from file {file_path}: {e}")
            return None

    def list_active_dynamic_tools(self) -> Dict[str, Any]:
        """Return list of all dynamically created and healed tools."""
        return {
            "success": True,
            "count": len(self.active_dynamic_tools),
            "tools": list(self.active_dynamic_tools.values())
        }

    @staticmethod
    def _extract_python_code(text: str) -> str:
        """Extract Python code from markdown code fences or raw string."""
        if "```python" in text:
            match = re.search(r"```python\s*(.*?)\s*```", text, re.DOTALL)
            if match:
                return match.group(1).strip()
        elif "```" in text:
            match = re.search(r"```\s*(.*?)\s*```", text, re.DOTALL)
            if match:
                return match.group(1).strip()
        return text.strip()


# Global self-healing synthesizer instance
self_healing_synthesizer = SelfHealingToolSynthesizer()
