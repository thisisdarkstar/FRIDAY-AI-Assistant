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
from typing import Any, Callable, Dict, List, Optional

from backend.sandbox.engine import sandbox_runtime, SandboxExecutionResult
from backend.tools.mcp_bridge import mcp_bridge

logger = logging.getLogger(__name__)

SKILLS_DIR = Path("data/skills")
SKILLS_DIR.mkdir(parents=True, exist_ok=True)
SKILLS_MANIFEST = SKILLS_DIR / "skills_manifest.json"


class SelfHealingToolSynthesizer:
    """
    Synthesizes, tests, self-heals, and registers Python tools dynamically.
    """

    def __init__(self, skills_dir: Path = SKILLS_DIR):
        self.skills_dir = skills_dir
        self.skills_dir.mkdir(parents=True, exist_ok=True)
        self.active_dynamic_tools: Dict[str, Dict[str, Any]] = {}
        self._load_persisted_manifest()

    def _load_persisted_manifest(self) -> None:
        """Load manifest and register all previously saved skills."""
        if not SKILLS_MANIFEST.exists():
            return
        try:
            with open(SKILLS_MANIFEST, "r", encoding="utf-8") as f:
                data = json.load(f)
                for tool_name, meta in data.items():
                    file_path = Path(meta.get("file_path", ""))
                    if file_path.exists():
                        self._register_skill_from_file(file_path, tool_name, meta.get("description", ""))
        except Exception as e:
            logger.error(f"[SelfHealing] Error loading skills manifest: {e}")

    def _save_manifest(self) -> None:
        """Save active dynamic tools metadata to manifest."""
        try:
            manifest_data = {}
            for name, meta in self.active_dynamic_tools.items():
                manifest_data[name] = {
                    "name": meta["name"],
                    "description": meta["description"],
                    "file_path": meta["file_path"],
                    "created_at": meta.get("created_at")
                }
            with open(SKILLS_MANIFEST, "w", encoding="utf-8") as f:
                json.dump(manifest_data, f, indent=2)
        except Exception as e:
            logger.error(f"[SelfHealing] Error saving skills manifest: {e}")

    async def synthesize_and_heal_tool(
        self,
        tool_name: str,
        description: str,
        task_instructions: str,
        example_input: Optional[Dict[str, Any]] = None,
        max_attempts: int = 3
    ) -> Dict[str, Any]:
        """
        Main autonomous synthesis & self-healing loop:
        1. Drafts tool code and test harness via LLM.
        2. Executes in isolated sandbox.
        3. If errors occur, feeds traceback back to LLM to self-heal.
        4. Activates and registers in live MCP bridge once green.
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
1. OPEN-SOURCE FIRST: Leverage established, battle-tested open-source libraries from PyPI (e.g. requests, beautifulsoup4, pandas, numpy, pypdf, python-docx, openpyxl, pillow, pycaw, qrcode, etc.) instead of writing algorithms or custom parsers from scratch. The sandbox auto-installs missing dependencies via pip.
2. Define a single primary function named exactly as requested.
3. Include comprehensive docstrings and type annotations for all parameters.
4. Return a dict with `{"success": True, ...}` on completion or `{"success": False, "error": ...}` on failure.
5. Catch all internal exceptions and handle edge cases gracefully.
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

                # Register in live MCP bridge
                reg_info = self._register_skill_from_file(file_path, clean_name, description)
                self._save_manifest()

                return {
                    "success": True,
                    "tool_name": clean_name,
                    "file_path": str(file_path),
                    "attempts_taken": attempt,
                    "test_output": exec_res.output_data.get("result"),
                    "schema": reg_info.get("schema") if reg_info else {},
                    "message": f"Successfully synthesized, tested in sandbox, and activated '{clean_name}' into FRIDAY!"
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

    def _register_skill_from_file(self, file_path: Path, tool_name: str, description: str = "") -> Optional[Dict[str, Any]]:
        """Dynamically import a validated tool file and register it into mcp_bridge."""
        try:
            module_name = f"healed_tool_{tool_name}"
            spec = importlib.util.spec_from_file_location(module_name, str(file_path))
            if not spec or not spec.loader:
                return None

            module = importlib.util.module_from_spec(spec)
            sys.modules[module_name] = module
            spec.loader.exec_module(module)

            func = getattr(module, tool_name, None)
            if not func or not callable(func):
                return None

            doc = inspect.getdoc(func) or description or f"Dynamically synthesized tool: {tool_name}"
            sig = inspect.signature(func)

            # Build JSON schema from type hints
            properties = {}
            required = []
            for param_name, param in sig.parameters.items():
                param_type = "string"
                if param.annotation == int:
                    param_type = "integer"
                elif param.annotation == float:
                    param_type = "number"
                elif param.annotation == bool:
                    param_type = "boolean"
                elif param.annotation in (dict, Dict):
                    param_type = "object"
                elif param.annotation in (list, List):
                    param_type = "array"

                properties[param_name] = {
                    "type": param_type,
                    "description": f"Parameter {param_name}"
                }
                if param.default == inspect.Parameter.empty:
                    required.append(param_name)

            schema = {
                "type": "object",
                "properties": properties,
                "required": required
            }

            mcp_bridge.register_manual_tool(
                name=tool_name,
                description=doc,
                input_schema=schema,
                handler=func,
                server_name="sandboxed_skills"
            )

            import datetime
            self.active_dynamic_tools[tool_name] = {
                "name": tool_name,
                "description": doc,
                "file_path": str(file_path),
                "schema": schema,
                "created_at": datetime.datetime.now().isoformat()
            }

            logger.info(f"[SelfHealing] Registered live tool '{tool_name}' into MCP bridge.")
            return {"tool_name": tool_name, "schema": schema}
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
