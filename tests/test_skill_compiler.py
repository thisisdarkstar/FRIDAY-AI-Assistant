"""
Tests for Phase 4: Autonomous Skill Compiler & Playbook Memory
"""

import os
import tempfile
import time
import unittest

from backend.agent.skill_compiler import SkillCompiler, skill_compiler
from backend.agent.state import TaskContext, TaskPlan, TaskStep, TaskStatus, WorldState, TaskState
from backend.memory.store import MemoryStore


class TestSkillCompiler(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, "test_memory.db")
        self.store = MemoryStore(db_path=self.db_path)

    def tearDown(self):
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_memory_store_playbook_crud(self):
        # 1. Save
        pb_id = self.store.save_playbook(
            name="Test Playbook",
            intent_pattern=r"^test goal$",
            parameters_schema={"key": "val"},
            steps_template=[{"id": "s1", "action_name": "test_action", "arguments": {}}],
            description="Testing CRUD"
        )
        self.assertTrue(pb_id.startswith("pb_"))

        # 2. Get
        pb = self.store.get_playbook(pb_id)
        self.assertIsNotNone(pb)
        self.assertEqual(pb["name"], "Test Playbook")
        self.assertEqual(pb["usage_count"], 0)

        # 3. Stats increment
        self.store.increment_playbook_stats(pb_id, duration_ms=120, success=True)
        pb_updated = self.store.get_playbook(pb_id)
        self.assertEqual(pb_updated["usage_count"], 1)
        self.assertEqual(pb_updated["success_count"], 1)
        self.assertEqual(pb_updated["average_duration_ms"], 120)

        # 4. List
        all_pbs = self.store.list_playbooks()
        self.assertEqual(len(all_pbs), 1)

        # 5. Delete
        del_ok = self.store.delete_playbook(pb_id)
        self.assertTrue(del_ok)
        self.assertIsNone(self.store.get_playbook(pb_id))

    def test_playbook_matching_and_hydration(self):
        # Match foundational "open {target} on {browser}"
        t0 = time.time()
        match = skill_compiler.match_playbook("open youtube on brave")
        elapsed_ms = (time.time() - t0) * 1000

        self.assertIsNotNone(match)
        self.assertLess(elapsed_ms, 25.0)  # sub-25ms in python, typically < 2ms
        self.assertEqual(match.extracted_parameters.get("target"), "youtube")
        self.assertEqual(match.extracted_parameters.get("browser"), "brave")

        plan = match.plan
        self.assertEqual(len(plan.steps), 1)
        step = plan.steps[0]
        self.assertEqual(step.action_name, "launch_app")
        self.assertEqual(step.arguments.get("app_name"), "youtube")
        self.assertEqual(step.arguments.get("browser"), "brave")

    def test_pdf_merge_playbook_hydration(self):
        match = skill_compiler.match_playbook("merge pdf file1.pdf, file2.pdf into combined.pdf")
        self.assertIsNotNone(match)
        plan = match.plan
        self.assertEqual(len(plan.steps), 1)
        step = plan.steps[0]
        self.assertEqual(step.action_name, "merge_pdf_documents")
        self.assertEqual(step.arguments.get("output_path"), "combined.pdf")
        self.assertEqual(step.arguments.get("input_paths"), ["file1.pdf", "file2.pdf"])

    def test_compile_from_completed_task(self):
        task = TaskContext(
            task_id="task_test_compilation",
            goal="archive quarterly spreadsheets",
            state=TaskState.COMPLETED
        )
        task.plan = TaskPlan(
            goal="archive quarterly spreadsheets",
            steps=[
                TaskStep(
                    id="step_1",
                    description="Copy spreadsheets to archive",
                    action_name="copy_file",
                    arguments={"source": "q3.xlsx", "destination": "archive/q3.xlsx"},
                    status=TaskStatus.COMPLETED
                )
            ]
        )

        compiled_id = skill_compiler.compile_from_task(task)
        self.assertIsNotNone(compiled_id)

        # Ensure the newly compiled playbook can immediately be matched
        match = skill_compiler.match_playbook("archive quarterly spreadsheets")
        self.assertIsNotNone(match)
        self.assertEqual(match.playbook_id, compiled_id)
        self.assertEqual(len(match.plan.steps), 1)
        self.assertEqual(match.plan.steps[0].action_name, "copy_file")


if __name__ == "__main__":
    unittest.main()
