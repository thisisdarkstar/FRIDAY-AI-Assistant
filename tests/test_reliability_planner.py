"""
Planner reliability tests (Step 4): timer cancel/pause/resume fast-path parsing.

Regression coverage for the previous ``match.re.groups`` defect, which mis-derived the
'all' flag and could raise on the zero-group fallback patterns.
"""

from backend.agent.planner import TaskPlanner
from backend.agent.state import WorldState


planner = TaskPlanner()
_world = WorldState()


def _plan(goal):
    return planner._try_fast_path_plan(goal, _world)


def test_cancel_timer_single():
    plan = _plan("cancel the timer")
    assert plan is not None
    assert plan.steps[0].action_name == "cancel_timer"
    assert plan.steps[0].arguments["target"] == "active"


def test_cancel_all_timers():
    plan = _plan("cancel all timers")
    assert plan is not None
    assert plan.steps[0].action_name == "cancel_timer"
    assert plan.steps[0].arguments["target"] == "all"


def test_cancel_timer_fallback_pattern():
    # Zero-group fallback pattern must not raise and must resolve to 'active'.
    plan = _plan("timer cancel")
    assert plan is not None
    assert plan.steps[0].action_name == "cancel_timer"
    assert plan.steps[0].arguments["target"] == "active"


def test_pause_timer_and_all():
    plan = _plan("pause the timer")
    assert plan is not None and plan.steps[0].action_name == "pause_timer"
    assert plan.steps[0].arguments["target"] == "active"

    plan_all = _plan("pause all timers")
    assert plan_all.steps[0].arguments["target"] == "all"


def test_pause_timer_fallback_pattern():
    plan = _plan("timer pause")
    assert plan is not None
    assert plan.steps[0].action_name == "pause_timer"
    assert plan.steps[0].arguments["target"] == "active"


def test_resume_timer_and_all():
    plan = _plan("resume the timer")
    assert plan is not None and plan.steps[0].action_name == "resume_timer"
    assert plan.steps[0].arguments["target"] == "active"

    plan_all = _plan("resume all timers")
    assert plan_all.steps[0].arguments["target"] == "all"


def test_resume_timer_fallback_pattern():
    plan = _plan("timer resume")
    assert plan is not None
    assert plan.steps[0].action_name == "resume_timer"
    assert plan.steps[0].arguments["target"] == "active"
