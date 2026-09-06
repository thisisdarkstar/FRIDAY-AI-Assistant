"""
FRIDAY Autonomous Coding & Self-Debugging Agent
Aider-style multi-file reasoning, automated diff generation, and test-driven self-debugging loops.
"""

import asyncio
import json
import logging
import os
import subprocess
from typing import Any, Dict, List, Optional

from backend.tools.files import read_file, write_file
from backend.tools.coding import run_terminal_command

logger = logging.getLogger(__name__)


class AutonomousCodingEngine:
    """Orchestrates code generation, automated refactoring, and test-driven self-debugging loops."""

    async def refactor_file(self, file_path: str, instruction: str) -> Dict[str, Any]:
        """Read a file, send it with instructions to the LLM, and apply the updated code."""
        from backend.agent.core import friday_agent
        read_res = read_file(file_path)
        if not read_res.get("success"):
            return {"success": False, "error": f"Cannot read file: {read_res.get('error')}"}

        original_code = read_res["content"]
        prompt = f"""You are an expert software engineer.
Instruction: {instruction}

Target File: {file_path}

Existing Code:
```
{original_code}
```

Return ONLY the complete updated file content inside a single markdown code fence (```python or language).
Do NOT include preamble, conversational filler, or commentary outside the code block."""

        res = await friday_agent.run_step(prompt)
        raw_text = res.get("response", "")

        # Extract code from markdown code block
        extracted_code = ""
        if "```" in raw_text:
            parts = raw_text.split("```")
            for i in range(1, len(parts), 2):
                block = parts[i]
                lines = block.splitlines()
                if lines and lines[0].strip().lower() in {"python", "py", "javascript", "js", "html", "css", "json", "typescript", "ts", "rust", "cpp", "c", "bash", "sh"}:
                    extracted_code = "\n".join(lines[1:])
                else:
                    extracted_code = block
                break
        else:
            extracted_code = raw_text.strip()

        if not extracted_code.strip():
            return {"success": False, "error": "No valid code generated from LLM"}

        # Write updated content
        write_res = write_file(file_path, extracted_code, overwrite=True)
        return {
            "success": True,
            "file_path": file_path,
            "bytes_written": write_res.get("bytes_written"),
            "message": f"Updated {file_path} successfully based on: '{instruction}'"
        }

    async def run_test_and_debug_loop(
        self,
        test_command: str = "pytest",
        target_file: Optional[str] = None,
        max_attempts: int = 3
    ) -> Dict[str, Any]:
        """Execute a test command. If it fails, feed the traceback to the LLM to patch the file iteratively."""
        history_log = []

        for attempt in range(1, max_attempts + 1):
            logger.info(f"[Self-Debug Loop] Attempt {attempt}/{max_attempts}: Running '{test_command}'...")
            test_res = run_terminal_command(test_command, timeout_seconds=45)
            
            if test_res.get("success"):
                logger.info(f"[Self-Debug Loop] Test passed on attempt {attempt}!")
                return {
                    "success": True,
                    "attempts": attempt,
                    "stdout": test_res.get("stdout"),
                    "message": f"Tests passed successfully on attempt {attempt}!",
                    "history": history_log
                }

            stdout = test_res.get("stdout", "")
            stderr = test_res.get("stderr", "")
            error_output = f"STDOUT:\n{stdout}\n\nSTDERR:\n{stderr}"
            history_log.append({"attempt": attempt, "error": error_output})

            logger.warning(f"[Self-Debug Loop] Test failed on attempt {attempt}. Diagnosing...")
            if attempt == max_attempts:
                break

            if target_file and os.path.exists(target_file):
                file_content = read_file(target_file).get("content", "")
                fix_prompt = f"""The automated test suite failed with the following traceback:
```
{error_output[-2500:]}
```

Target File to fix ({target_file}):
```
{file_content}
```

Fix the bug in the code so that the tests pass. Return ONLY the complete updated source code for {target_file} in a code fence."""

                refactor_res = await self.refactor_file(target_file, fix_prompt)
                if not refactor_res.get("success"):
                    logger.error(f"Failed to apply auto-fix: {refactor_res.get('error')}")

        return {
            "success": False,
            "attempts": max_attempts,
            "error": "Max debug attempts reached without passing all tests.",
            "last_output": error_output,
            "history": history_log
        }


# Global coding engine instance
coding_engine = AutonomousCodingEngine()


def register_coding_workflow_tools(bridge: Any) -> None:
    """Register autonomous coding workflows into MCP bridge."""
    bridge.register_manual_tool(
        name="refactor_code_file",
        description="Refactor or modify a code file according to specific requirements or bug descriptions",
        input_schema={
            "type": "object",
            "properties": {
                "file_path": {"type": "string", "description": "Path to the code file to modify"},
                "instruction": {"type": "string", "description": "Detailed instructions on what to change or fix"}
            },
            "required": ["file_path", "instruction"]
        },
        handler=coding_engine.refactor_file,
        server_name="coding"
    )

    bridge.register_manual_tool(
        name="auto_debug_tests",
        description="Run a test suite (e.g. pytest) and autonomously fix any failing code in a target file",
        input_schema={
            "type": "object",
            "properties": {
                "test_command": {"type": "string", "description": "Command to run tests (default: pytest)"},
                "target_file": {"type": "string", "description": "Path to the file suspected of causing test failure"},
                "max_attempts": {"type": "integer", "description": "Max iterations to try fixing the bug (default: 3)"}
            }
        },
        handler=coding_engine.run_test_and_debug_loop,
        server_name="coding"
    )
