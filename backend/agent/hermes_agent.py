"""
FRIDAY Hermes Autonomous Agent Architecture (Inspired by NousResearch Hermes Agent)
Features:
1. Autonomous Self-Improving Skill Creation & Dynamic Tool Registration
2. Persistent Skill Store in data/skills/
3. Multi-Step Goal Planning & Execution Loop
4. Sub-task Observation & Self-Correction
"""

import asyncio
import importlib.util
import inspect
import json
import logging
import os
import sys
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from backend.memory.store import memory_store
from backend.tools.mcp_bridge import mcp_bridge

logger = logging.getLogger(__name__)

SKILLS_DIR = Path("data/skills")
SKILLS_DIR.mkdir(parents=True, exist_ok=True)


class HermesAgentEngine:
    """
    Autonomous Hermes Agent based on the NousResearch Hermes Agent Paradigm.
    Maintains persistent memory, self-creates and evolves skills, and orchestrates multi-step workflows.
    """

    def __init__(self, skills_path: Path = SKILLS_DIR):
        self.skills_path = skills_path
        self.learned_skills: Dict[str, Dict[str, Any]] = {}
        self.load_persisted_skills()

    def load_persisted_skills(self) -> None:
        """Load and register all Python skills persisted in data/skills/."""
        if not self.skills_path.exists():
            return

        for skill_file in self.skills_path.glob("*.py"):
            if skill_file.name.startswith("__"):
                continue
            try:
                self._import_and_register_skill_file(skill_file)
            except Exception as e:
                logger.error(f"[HermesAgent] Failed to load persisted skill {skill_file.name}: {e}")

    def _import_and_register_skill_file(self, file_path: Path) -> Optional[Dict[str, Any]]:
        """Dynamically import a Python skill file and register functions into the MCP bridge."""
        module_name = f"hermes_skill_{file_path.stem}"
        spec = importlib.util.spec_from_file_location(module_name, str(file_path))
        if not spec or not spec.loader:
            return None

        module = importlib.util.module_from_spec(spec)
        sys.modules[module_name] = module
        spec.loader.exec_module(module)

        # Look for functions decorated with @hermes_skill or functions defined in module
        registered_count = 0
        for name, func in inspect.getmembers(module, inspect.isfunction):
            if name.startswith("_") or func.__module__ != module_name:
                continue

            doc = inspect.getdoc(func) or f"Custom Hermes skill: {name}"
            sig = inspect.signature(func)
            
            # Build basic JSON schema from signature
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
                elif param.annotation == dict or param.annotation == Dict:
                    param_type = "object"
                elif param.annotation == list or param.annotation == List:
                    param_type = "array"

                properties[param_name] = {"type": param_type, "description": f"Parameter {param_name}"}
                if param.default == inspect.Parameter.empty:
                    required.append(param_name)

            schema = {
                "type": "object",
                "properties": properties,
                "required": required
            }

            mcp_bridge.register_manual_tool(
                name=name,
                description=doc,
                input_schema=schema,
                handler=func,
                server_name="hermes_skills"
            )
            self.learned_skills[name] = {
                "name": name,
                "description": doc,
                "file": str(file_path),
                "schema": schema
            }
            registered_count += 1
            logger.info(f"[HermesAgent] Registered learned skill '{name}' from {file_path.name}")

        return {"module": module_name, "skills_registered": registered_count}

    async def create_new_skill(self, skill_name: str, python_code: str, description: str = "") -> Dict[str, Any]:
        """
        Hermes Autonomous Skill Creation.
        Writes new Python tool code to data/skills/{skill_name}.py and immediately activates it in the MCP bridge.
        """
        clean_name = skill_name.strip().lower().replace(" ", "_").replace("-", "_")
        target_file = self.skills_path / f"{clean_name}.py"

        # Validate python syntax before saving
        try:
            compile(python_code, str(target_file), 'exec')
        except SyntaxError as e:
            return {"success": False, "error": f"Invalid Python syntax in skill: {e}"}

        try:
            with open(target_file, "w", encoding="utf-8") as f:
                f.write(f'"""\nHermes Autonomous Skill: {skill_name}\nDescription: {description}\n"""\n\n')
                f.write(python_code)

            reg_result = self._import_and_register_skill_file(target_file)
            return {
                "success": True,
                "skill_name": clean_name,
                "file_path": str(target_file),
                "message": f"Successfully created and activated new Hermes skill '{clean_name}'!"
            }
        except Exception as e:
            logger.error(f"[HermesAgent] Error creating skill {skill_name}: {e}")
            return {"success": False, "error": str(e)}

    def list_learned_skills(self) -> Dict[str, Any]:
        """List all skills created or learned by the Hermes Agent."""
        return {
            "success": True,
            "count": len(self.learned_skills),
            "skills": list(self.learned_skills.values())
        }

    async def execute_autonomous_goal(self, goal: str, max_steps: int = 5) -> Dict[str, Any]:
        """
        Multi-step autonomous execution loop inspired by NousResearch Hermes Agent.
        Decomposes high-level goal, executes tools, evaluates feedback, and adapts until finished.
        """
        from backend.agent.core import friday_agent
        execution_trace = []

        logger.info(f"[HermesAgent] Starting autonomous goal execution: '{goal}'")
        current_context = f"Goal: {goal}\n"

        for step in range(1, max_steps + 1):
            logger.info(f"[HermesAgent] Step {step}/{max_steps}...")
            step_prompt = f"""You are the Hermes Autonomous Agent.
Your ultimate goal is: {goal}

Current progress and previous tool observations:
{current_context}

Decide the next action or tool to execute. If the goal is fully accomplished, provide the final answer clearly."""

            res = await friday_agent.run_step(step_prompt)
            response_text = res.get("response", "")
            tools_called = res.get("tools_called", [])

            execution_trace.append({
                "step": step,
                "tools_called": tools_called,
                "response": response_text
            })

            # Check if finished or needs more steps
            if not tools_called and ("completed" in response_text.lower() or "finished" in response_text.lower() or step > 1):
                logger.info(f"[HermesAgent] Goal completed on step {step}!")
                return {
                    "success": True,
                    "steps_taken": step,
                    "final_response": response_text,
                    "trace": execution_trace
                }

            current_context += f"\n[Step {step} Result]: {response_text}\n"

        return {
            "success": True,
            "steps_taken": max_steps,
            "final_response": response_text,
            "trace": execution_trace
        }


# Global Hermes Agent Engine instance
hermes_agent = HermesAgentEngine()


def register_hermes_agent_tools(bridge: Any) -> None:
    """Register Hermes Agent self-evolution and skill creation tools into MCP bridge."""
    bridge.register_manual_tool(
        name="hermes_create_skill",
        description="Autonomously write, persist, and activate a new custom Python skill/tool in data/skills/",
        input_schema={
            "type": "object",
            "properties": {
                "skill_name": {"type": "string", "description": "Short identifier name for the skill"},
                "python_code": {"type": "string", "description": "Complete Python function implementation with type annotations and docstring"},
                "description": {"type": "string", "description": "What this new skill does"}
            },
            "required": ["skill_name", "python_code"]
        },
        handler=hermes_agent.create_new_skill,
        server_name="hermes"
    )

    bridge.register_manual_tool(
        name="hermes_list_skills",
        description="List all dynamically learned and persisted Hermes skills",
        input_schema={"type": "object", "properties": {}},
        handler=hermes_agent.list_learned_skills,
        server_name="hermes"
    )

    bridge.register_manual_tool(
        name="hermes_autonomous_goal",
        description="Execute a complex multi-step autonomous goal with self-observation and tool chaining",
        input_schema={
            "type": "object",
            "properties": {
                "goal": {"type": "string", "description": "High-level goal or task to execute autonomously"},
                "max_steps": {"type": "integer", "description": "Maximum steps/iterations (default: 5)"}
            },
            "required": ["goal"]
        },
        handler=hermes_agent.execute_autonomous_goal,
        server_name="hermes"
    )
