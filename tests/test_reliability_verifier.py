"""
Verifier hardening tests (Step 4).

Ensures verify_step only reports success on POSITIVE evidence, so the assistant never
claims a false completion when a tool result is ambiguous.
"""

import asyncio

from backend.agent.verifier import GoalVerifier
from backend.agent.state import TaskStep, WorldState


verifier = GoalVerifier()
_world = WorldState()


def _verify(result):
    step = TaskStep(id="s", description="d", action_name="some_tool")
    step.result = result
    return asyncio.run(verifier.verify_step(step, _world))


def test_explicit_success_verifies():
    assert _verify({"success": True, "message": "ok"}) is True


def test_explicit_failure_does_not_verify():
    assert _verify({"success": False, "error": "boom"}) is False


def test_error_key_does_not_verify():
    assert _verify({"error": "something went wrong"}) is False


def test_timed_out_does_not_verify():
    assert _verify({"timed_out": True}) is False


def test_blocked_by_policy_does_not_verify():
    assert _verify({"blocked_by_policy": True, "error": "denied"}) is False


def test_ambiguous_dict_does_not_verify():
    # No success/error/predicates -> must be UNVERIFIED (previously wrongly returned True).
    assert _verify({"note": "did something maybe"}) is False


def test_none_result_does_not_verify():
    assert _verify(None) is False


def test_nested_success_verifies():
    assert _verify({"result": {"success": True}}) is True
