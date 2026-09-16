"""
Tests for Phase 3: Two-Phase System Control and Confirmation Guardrails
"""

import time
import unittest
from backend.agent.confirmation import ConfirmationManager, confirmation_manager
from backend.server.policy import SafetyPolicyEngine, PolicyDecision
from backend.agent.intent_parser import intent_parser
from backend.agent.planner import task_planner
from backend.agent.state import WorldState


class TestConfirmationGuardrails(unittest.TestCase):
    def setUp(self):
        self.mgr = ConfirmationManager()
        self.policy = SafetyPolicyEngine()

    def test_confirmation_lifecycle_approval(self):
        req = self.mgr.create_request(
            action="shutdown_system",
            description="Shut down PC",
            tool_name="shutdown_system",
            arguments={"delay_seconds": 0}
        )
        self.assertEqual(req.status, "pending")
        self.assertFalse(req.is_expired)

        # Test natural language approval
        result = self.mgr.check_natural_language_response("yes, please proceed")
        self.assertIsNotNone(result)
        approved, msg, target_tool, target_args = result
        self.assertTrue(approved)
        self.assertEqual(target_tool, "shutdown_system")
        self.assertTrue(target_args.get("confirmed"))

        # Re-confirming should now fail
        success, _, _, _ = self.mgr.confirm(req.token)
        self.assertFalse(success)

    def test_confirmation_lifecycle_rejection(self):
        req = self.mgr.create_request(
            action="restart_system",
            description="Restart PC",
            tool_name="restart_system",
            arguments={"delay_seconds": 0}
        )
        self.assertEqual(req.status, "pending")

        # Test natural language rejection
        result = self.mgr.check_natural_language_response("no, stop that")
        self.assertIsNotNone(result)
        approved, msg, target_tool, target_args = result
        self.assertFalse(approved)
        self.assertEqual(req.status, "rejected")

    def test_confirmation_expiry(self):
        req = self.mgr.create_request(
            action="shutdown_system",
            description="Shut down PC",
            tool_name="shutdown_system",
            arguments={},
            ttl_seconds=1
        )
        time.sleep(1.1)
        self.assertTrue(req.is_expired)
        success, msg, _, _ = self.mgr.confirm(req.token)
        self.assertFalse(success)
        self.assertEqual(req.status, "expired")

    def test_safety_policy_dangerous_actions(self):
        # Unconfirmed shutdown requires confirmation
        decision, reason = self.policy.evaluate("shutdown_system", {"confirmed": False})
        self.assertEqual(decision, PolicyDecision.CONFIRMATION_REQUIRED)

        # Confirmed shutdown is allowed
        decision, reason = self.policy.evaluate("shutdown_system", {"confirmed": True})
        self.assertEqual(decision, PolicyDecision.ALLOW)

        # System directory protection
        decision, reason = self.policy.evaluate("delete_file", {"file_path": "C:\\Windows\\System32\\cmd.exe"})
        self.assertEqual(decision, PolicyDecision.DENY)

        # Critical OS process protection
        decision, reason = self.policy.evaluate("kill_process", {"process_name": "explorer.exe"})
        self.assertEqual(decision, PolicyDecision.DENY)

    def test_system_control_intent_planning(self):
        # 1. Lock Workstation
        parsed_lock = intent_parser.parse("lock my pc")
        self.assertIsNotNone(parsed_lock)
        self.assertEqual(parsed_lock.domain, "system")
        self.assertEqual(parsed_lock.action, "lock")
        plan_lock = task_planner._build_plan_from_parsed_intent("lock my pc", parsed_lock)
        self.assertIsNotNone(plan_lock)
        self.assertEqual(plan_lock.steps[0].action_name, "lock_workstation")

        # 2. Sleep System
        parsed_sleep = intent_parser.parse("put computer to sleep")
        self.assertIsNotNone(parsed_sleep)
        self.assertEqual(parsed_sleep.domain, "system")
        self.assertEqual(parsed_sleep.action, "sleep")
        plan_sleep = task_planner._build_plan_from_parsed_intent("put computer to sleep", parsed_sleep)
        self.assertIsNotNone(plan_sleep)
        self.assertEqual(plan_sleep.steps[0].action_name, "sleep_system")

        # 3. Shutdown System (Unconfirmed by default)
        parsed_shut = intent_parser.parse("shut down the computer")
        self.assertIsNotNone(parsed_shut)
        self.assertEqual(parsed_shut.domain, "system")
        self.assertEqual(parsed_shut.action, "shutdown")
        plan_shut = task_planner._build_plan_from_parsed_intent("shut down the computer", parsed_shut)
        self.assertIsNotNone(plan_shut)
        self.assertEqual(plan_shut.steps[0].action_name, "shutdown_system")
        self.assertFalse(plan_shut.steps[0].arguments.get("confirmed", True))


if __name__ == "__main__":
    unittest.main()
