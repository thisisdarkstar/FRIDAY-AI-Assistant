"""
FRIDAY Autonomous Skill Compiler
Compiles successful execution traces into parameterized, reusable Playbooks.
Enables instant sub-5ms plan synthesis for recurring desktop automation workflows
without invoking expensive LLM reasoning passes.
"""

from dataclasses import dataclass
import json
import logging
import re
import time
from typing import Any, Dict, List, Optional, Tuple

from backend.agent.state import TaskContext, TaskPlan, TaskStep, TaskStatus, SuccessPredicate
from backend.memory.store import memory_store

logger = logging.getLogger(__name__)


@dataclass
class CompiledPlaybookMatch:
    playbook_id: str
    name: str
    extracted_parameters: Dict[str, Any]
    plan: TaskPlan


class SkillCompiler:
    """
    Synthesizes and retrieves parameterized Playbooks from memory.
    """

    def __init__(self):
        self._seed_default_playbooks_if_empty()

    def _seed_default_playbooks_if_empty(self) -> None:
        """Seed or sync foundational playbooks in SQLite."""
        try:
            # Playbook 1: Targeted Browser Launch ("open {target} on {browser}")
            memory_store.save_playbook(
                playbook_id="pb_open_on_browser",
                name="Targeted Browser Launch",
                intent_pattern=r"^(?:open|launch)\s+(?P<target>https?://\S+|[a-zA-Z0-9_\.\-]+)\s+(?:on|in|using)\s+(?P<browser>[a-zA-Z0-9_\.\-]+)$",
                description="Launch a specific website or URL inside a designated browser (Brave, Chrome, Edge, Firefox)",
                parameters_schema={"target": "string", "browser": "string"},
                steps_template=[
                    {
                        "id": "step_1_launch",
                        "description": "Launch {{target}} on {{browser}}",
                        "action_name": "launch_app",
                        "arguments": {"app_name": "{{target}}", "app_name_or_path": "{{target}}", "browser": "{{browser}}"}
                    }
                ],
                terminal_predicates=[]
            )

            # Playbook 2: Multi-PDF Merge Workflow
            memory_store.save_playbook(
                playbook_id="pb_merge_pdfs",
                name="Merge PDF Documents",
                intent_pattern=r"^merge\s+pdfs?\s+(?P<paths>.+?)\s+(?:in|into|to)\s+(?P<output_path>\S+\.pdf)$",
                description="Merge multiple PDF files into a single destination PDF file",
                parameters_schema={"paths": "string", "output_path": "string"},
                steps_template=[
                    {
                        "id": "step_1_merge",
                        "description": "Merge PDF files into {{output_path}}",
                        "action_name": "merge_pdf_documents",
                        "arguments": {"input_paths": "{{paths_list}}", "output_path": "{{output_path}}"}
                    }
                ],
                terminal_predicates=[
                    {"predicate_type": "file_exists", "target": "{{output_path}}"}
                ]
            )

            # Playbook 3: Focus & Snap Window
            memory_store.save_playbook(
                playbook_id="pb_snap_window",
                name="Focus and Snap Window",
                intent_pattern=r"^snap\s+(?P<window>.+?)\s+to\s+(?P<position>left|right|top|bottom|maximize)$",
                description="Focus target window and snap to screen edge",
                parameters_schema={"window": "string", "position": "string"},
                steps_template=[
                    {
                        "id": "step_1_focus",
                        "description": "Focus window {{window}}",
                        "action_name": "focus_window",
                        "arguments": {"title_keyword": "{{window}}"}
                    },
                    {
                        "id": "step_2_snap",
                        "description": "Snap window to {{position}}",
                        "action_name": "snap_window",
                        "arguments": {"title_keyword": "{{window}}", "position": "{{position}}"}
                    }
                ],
                terminal_predicates=[]
            )
            logger.info("[SkillCompiler] Seeded default foundational playbooks in SQLite.")
        except Exception as e:
            logger.debug(f"[SkillCompiler] Seed error: {e}")

    def compile_from_task(self, task: TaskContext) -> Optional[str]:
        """
        Synthesize a reusable parameterized Playbook from a successfully completed task trace.
        """
        if not task.plan or not task.plan.steps:
            return None

        # Ensure all steps completed successfully
        if not all(s.status == TaskStatus.COMPLETED for s in task.plan.steps):
            return None

        goal = task.goal.strip()
        steps = task.plan.steps

        # Generate generalized steps template
        steps_template = []
        for s in steps:
            steps_template.append({
                "id": s.id,
                "description": s.description,
                "action_name": s.action_name,
                "arguments": s.arguments
            })

        # Generate basic regex pattern from the goal
        escaped_goal = re.escape(goal)
        pattern = f"^{escaped_goal}$"

        name = f"Playbook: {goal[:30]}"
        playbook_id = memory_store.save_playbook(
            name=name,
            intent_pattern=pattern,
            parameters_schema={},
            steps_template=steps_template,
            description=f"Auto-compiled skill from verified task '{goal}'",
            terminal_predicates=[p.model_dump() if hasattr(p, "model_dump") else p.dict() for p in task.plan.terminal_predicates] if task.plan.terminal_predicates else []
        )
        logger.info(f"[SkillCompiler] Successfully compiled playbook '{playbook_id}' from task: '{goal}'")
        return playbook_id

    def match_playbook(self, goal: str) -> Optional[CompiledPlaybookMatch]:
        """
        Find and instantiate a matching playbook for the user goal in <5ms.
        """
        t0 = time.time()
        clean_goal = goal.strip()
        playbooks = memory_store.list_playbooks()

        for pb in playbooks:
            pattern = pb.get("intent_pattern")
            if not pattern:
                continue

            try:
                match = re.search(pattern, clean_goal, re.IGNORECASE)
            except Exception:
                continue

            if match:
                extracted = match.groupdict()

                # Hydrate steps template with extracted parameters
                hydrated_steps: List[TaskStep] = []
                for s_tpl in pb.get("steps_template", []):
                    hydrated_args = self._hydrate_args(s_tpl.get("arguments", {}), extracted)
                    hydrated_desc = self._hydrate_string(s_tpl.get("description", ""), extracted)
                    hydrated_steps.append(
                        TaskStep(
                            id=s_tpl.get("id", f"step_{len(hydrated_steps)+1}"),
                            description=hydrated_desc,
                            action_name=s_tpl["action_name"],
                            arguments=hydrated_args
                        )
                    )

                # Hydrate terminal predicates
                hydrated_preds: List[SuccessPredicate] = []
                for p_tpl in pb.get("terminal_predicates", []):
                    pred_type = p_tpl.get("predicate_type") or p_tpl.get("name") or "custom"
                    pred_target = self._hydrate_string(p_tpl.get("target") or p_tpl.get("arguments", {}).get("path", ""), extracted)
                    hydrated_preds.append(
                        SuccessPredicate(
                            predicate_type=pred_type,
                            target=pred_target,
                            expected_value=p_tpl.get("expected_value", True)
                        )
                    )

                plan = TaskPlan(
                    goal=goal,
                    steps=hydrated_steps,
                    terminal_predicates=hydrated_preds
                )

                duration_ms = int((time.time() - t0) * 1000)
                logger.info(
                    f"[SkillCompiler] Matched Playbook '{pb['id']}' ({pb['name']}) for '{goal}' in {duration_ms}ms"
                )
                return CompiledPlaybookMatch(
                    playbook_id=pb["id"],
                    name=pb["name"],
                    extracted_parameters=extracted,
                    plan=plan
                )

        return None

    def _hydrate_string(self, text: str, params: Dict[str, Any]) -> str:
        res = text
        for k, v in params.items():
            res = res.replace(f"{{{{{k}}}}}", str(v))
        return res

    def _hydrate_args(self, args: Dict[str, Any], params: Dict[str, Any]) -> Dict[str, Any]:
        """Deeply replace {{param}} in arguments dictionary."""
        hydrated = {}
        for k, v in args.items():
            if isinstance(v, str):
                val = v
                # Special handle list parameter splitting e.g. {{paths_list}}
                if v == "{{paths_list}}" and "paths" in params:
                    raw_paths = str(params["paths"])
                    paths_list = [p.strip().strip("',\"") for p in re.split(r'[,;]|\band\b', raw_paths) if p.strip()]
                    hydrated[k] = paths_list
                    continue
                for pk, pv in params.items():
                    val = val.replace(f"{{{{{pk}}}}}", str(pv))
                hydrated[k] = val
            elif isinstance(v, dict):
                hydrated[k] = self._hydrate_args(v, params)
            elif isinstance(v, list):
                hydrated[k] = [
                    self._hydrate_string(item, params) if isinstance(item, str) else item
                    for item in v
                ]
            else:
                hydrated[k] = v
        return hydrated


# Global singleton skill compiler
skill_compiler = SkillCompiler()
