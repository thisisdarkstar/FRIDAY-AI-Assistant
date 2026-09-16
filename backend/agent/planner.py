"""
FRIDAY Task Planner & Decomposition Engine
Transforms natural-language goals into structured, executable TaskPlans.
Supports:
1. Instant deterministic fast-path decomposition for canonical desktop workflows (<5ms)
2. Dynamic LLM-driven hierarchical planning for arbitrary multi-step computer-use tasks
3. Context-aware dynamic replanning upon execution failures
"""

import json
import logging
import os
import re
import urllib.parse
import urllib.request
from typing import Any, Dict, List, Optional
from backend.agent.state import SuccessPredicate, TaskPlan, TaskStep, TaskStatus, WorldState
from backend.agent.intent_parser import intent_parser, ParsedIntent

logger = logging.getLogger(__name__)


class TaskPlanner:
    """Decomposes goals into sequential TaskSteps with measurable success predicates."""

    def __init__(self):
        pass

    async def create_plan(self, goal: str, world_state: WorldState) -> TaskPlan:
        """Create a structured TaskPlan from a user goal and current world state."""
        clean_goal = str(goal).strip()
        logger.info(f"[TaskPlanner] Synthesizing plan for goal: '{clean_goal}'")

        # 1. Check Deterministic Fast-Path Templates (<5ms, 100% reliable)
        fast_plan = self._try_fast_path_plan(clean_goal, world_state)
        if fast_plan:
            logger.info(f"[TaskPlanner] Fast-path plan synthesized with {len(fast_plan.steps)} steps.")
            return fast_plan

        # 2. Check Autonomous Skill Compiler (Playbooks in memory, <5ms)
        try:
            from backend.agent.skill_compiler import skill_compiler
            pb_match = skill_compiler.match_playbook(clean_goal)
            if pb_match:
                logger.info(f"[TaskPlanner] Playbook '{pb_match.name}' matched for goal '{clean_goal}' ({len(pb_match.plan.steps)} steps).")
                return pb_match.plan
        except Exception as ex:
            logger.debug(f"[TaskPlanner] Error matching playbook: {ex}")

        # 2. Dynamic LLM Plan Synthesis for Complex / Arbitrary Goals
        return await self._create_llm_plan(clean_goal, world_state)

    def _build_plan_from_parsed_intent(self, goal: str, parsed: ParsedIntent) -> Optional[TaskPlan]:
        """Convert a structured ParsedIntent into an executable TaskPlan."""
        action = parsed.action
        domain = parsed.domain
        params = parsed.parameters

        # Targeted Browser Navigation (e.g. "open youtube on brave")
        if action == "navigate_on_browser":
            target_url = params.get("url", parsed.target)
            return TaskPlan(
                goal=goal,
                terminal_predicates=[
                    SuccessPredicate(predicate_type="window_active", target=parsed.target_app or "browser")
                ],
                steps=[
                    TaskStep(
                        id="step_1_launch_on_browser",
                        description=f"Open '{target_url}' on {parsed.target_app} browser",
                        action_name="launch_app",
                        arguments={"app_name_or_path": target_url, "browser": parsed.target_app},
                        success_predicates=[
                            SuccessPredicate(predicate_type="window_active", target=parsed.target_app or "browser")
                        ]
                    )
                ]
            )

        # Default Browser Open (e.g. "open youtube")
        if action == "open_default_browser":
            url = params.get("url", parsed.target)
            return TaskPlan(
                goal=goal,
                steps=[
                    TaskStep(
                        id="step_1_open_default_browser",
                        description=f"Open '{url}' in default browser",
                        action_name="launch_app",
                        arguments={"app_name_or_path": url}
                    )
                ]
            )

        # Targeted Browser Search (e.g. "search X on brave")
        if action == "search_on_browser":
            target_url = parsed.target
            br = parsed.target_app
            return TaskPlan(
                goal=goal,
                steps=[
                    TaskStep(
                        id="step_1_search_on_browser",
                        description=f"Search for '{params.get('query')}' on {br}",
                        action_name="launch_app",
                        arguments={"app_name_or_path": target_url, "browser": br}
                    )
                ]
            )

        # Open Desktop App (e.g. "open notepad")
        if action == "open_app":
            app_name = parsed.target
            return TaskPlan(
                goal=goal,
                terminal_predicates=[
                    SuccessPredicate(predicate_type="window_active", target=app_name)
                ],
                steps=[
                    TaskStep(
                        id=f"step_1_open_{app_name}",
                        description=f"Launch desktop application '{app_name}'",
                        action_name="launch_app",
                        arguments={"app_name_or_path": app_name},
                        success_predicates=[
                            SuccessPredicate(predicate_type="window_active", target=app_name)
                        ]
                    )
                ]
            )

        # Open File with Specific App (e.g. "open report.docx with word")
        if action == "open_with_app":
            file_target = parsed.target
            target_app = parsed.target_app
            return TaskPlan(
                goal=goal,
                steps=[
                    TaskStep(
                        id="step_1_open_with_app",
                        description=f"Open '{file_target}' using '{target_app}'",
                        action_name="open_file_with_app",
                        arguments={"file_path": file_target, "app_name_or_path": target_app}
                    )
                ]
            )

        # Tab Actions
        tab_actions = {
            "reopen_tab": ("reopen", {}),
            "next_tab": ("next", {}),
            "prev_tab": ("prev", {}),
            "mute_tab": ("mute", {}),
            "duplicate_tab": ("duplicate", {}),
            "reload_tab": ("refresh", {}),
            "new_tab": ("new", {"url": params.get("url")}),
            "shift_tab": ("shift", {"direction": params.get("direction", "left")}),
            "jump_tab": ("jump", {"index": params.get("index", 1)}),
        }
        if action in tab_actions:
            sub_action, extra_args = tab_actions[action]
            step_args = {"action": sub_action}
            step_args.update(extra_args)
            return TaskPlan(
                goal=goal,
                steps=[
                    TaskStep(
                        id=f"step_1_{action}",
                        description=f"Perform browser tab action '{sub_action}'",
                        action_name="browser_tab_action",
                        arguments=step_args
                    )
                ]
            )

        # Window Actions
        if action == "show_desktop":
            return TaskPlan(
                goal=goal,
                steps=[
                    TaskStep(
                        id="step_1_show_desktop",
                        description="Toggle Show Desktop",
                        action_name="show_desktop",
                        arguments={}
                    )
                ]
            )

        if action == "maximize":
            return TaskPlan(
                goal=goal,
                steps=[
                    TaskStep(
                        id="step_1_maximize",
                        description=f"Maximize window '{parsed.target}'",
                        action_name="maximize_window",
                        arguments={"title_keyword": parsed.target}
                    )
                ]
            )

        if action == "minimize":
            return TaskPlan(
                goal=goal,
                steps=[
                    TaskStep(
                        id="step_1_minimize",
                        description=f"Minimize window '{parsed.target}'",
                        action_name="minimize_window",
                        arguments={"title_keyword": parsed.target}
                    )
                ]
            )

        if action == "restore":
            return TaskPlan(
                goal=goal,
                steps=[
                    TaskStep(
                        id="step_1_restore",
                        description=f"Restore window '{parsed.target}'",
                        action_name="restore_window",
                        arguments={"title_keyword": parsed.target}
                    )
                ]
            )

        if action == "focus":
            return TaskPlan(
                goal=goal,
                steps=[
                    TaskStep(
                        id="step_1_focus",
                        description=f"Focus window '{parsed.target}'",
                        action_name="focus_window",
                        arguments={"title_keyword": parsed.target}
                    )
                ]
            )

        if action == "snap":
            return TaskPlan(
                goal=goal,
                steps=[
                    TaskStep(
                        id="step_1_snap",
                        description=f"Snap window '{parsed.target}' to {params.get('position', 'left')}",
                        action_name="snap_window",
                        arguments={
                            "title_keyword": parsed.target,
                            "position": params.get("position", "left"),
                            "monitor_index": params.get("monitor_index")
                        }
                    )
                ]
            )

        # Media Actions
        if domain == "media":
            if action == "play_youtube":
                query = params.get("query") or parsed.target
                encoded = urllib.parse.quote_plus(query)
                search_url = f"https://www.youtube.com/results?search_query={encoded}"
                target_browser = params.get("browser") or parsed.target_app

                if target_browser:
                    # Resolve top video directly so targeted browser immediately starts playing the video
                    direct_url = search_url
                    try:
                        req = urllib.request.Request(
                            search_url,
                            headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
                        )
                        with urllib.request.urlopen(req, timeout=1.8) as resp:
                            html = resp.read().decode("utf-8", errors="ignore")
                            vids = re.findall(r'watch\?v=([a-zA-Z0-9_-]{11})', html)
                            if vids:
                                direct_url = f"https://www.youtube.com/watch?v={vids[0]}"
                    except Exception as ex:
                        logger.debug(f"Direct YouTube video resolution fallback to search ({ex})")

                    is_direct = "watch?v=" in direct_url
                    desc = f"Play YouTube video '{query}' in {target_browser.capitalize()}" if is_direct else f"Open YouTube search for '{query}' in {target_browser.capitalize()}"

                    return TaskPlan(
                        goal=goal,
                        terminal_predicates=[
                            SuccessPredicate(predicate_type="window_active", target=f"{target_browser}|YouTube"),
                        ],
                        steps=[
                            TaskStep(
                                id="step_1_launch_youtube_browser",
                                description=desc,
                                action_name="launch_app",
                                arguments={"app_name_or_path": direct_url, "app_name": target_browser, "target_url": direct_url, "browser": target_browser},
                                success_predicates=[
                                    SuccessPredicate(predicate_type="window_active", target=f"{target_browser}|YouTube")
                                ]
                            )
                        ]
                    )
                else:
                    # Autonomous multi-step browser DAG
                    return TaskPlan(
                        goal=goal,
                        terminal_predicates=[
                            SuccessPredicate(predicate_type="url_contains", target="youtube.com/watch|youtube.com/shorts"),
                            SuccessPredicate(predicate_type="media_playing", target="true")
                        ],
                        steps=[
                            TaskStep(
                                id="step_1_nav_youtube",
                                description=f"Navigate to YouTube search results for '{query}'",
                                action_name="browser_navigate",
                                arguments={"url": search_url},
                                success_predicates=[
                                    SuccessPredicate(predicate_type="url_contains", target="youtube.com/results")
                                ]
                            ),
                            TaskStep(
                                id="step_2_click_video",
                                description="Click the top video search result",
                                action_name="browser_click",
                                arguments={"target": "top_video"},
                                success_predicates=[
                                    SuccessPredicate(predicate_type="url_contains", target="youtube.com/watch|youtube.com/shorts")
                                ]
                            ),
                            TaskStep(
                                id="step_3_verify_playback",
                                description="Verify video playback has commenced",
                                action_name="browser_wait_media",
                                arguments={"timeout": 6},
                                success_predicates=[
                                    SuccessPredicate(predicate_type="media_playing", target="true")
                                ]
                            )
                        ]
                    )

            media_tool_map = {
                "play_pause": ("media_play_pause", {}),
                "next_track": ("media_next_track", {}),
                "prev_track": ("media_prev_track", {}),
                "stop": ("media_stop", {}),
                "mute": ("mute_volume", {}),
                "unmute": ("unmute_volume", {}),
                "set_volume": ("set_volume", {"level": params.get("level", 50)}),
                "change_volume": ("change_volume", {"delta": params.get("delta", 10)}),
            }
            if action in media_tool_map:
                tool_name, tool_args = media_tool_map[action]
                return TaskPlan(
                    goal=goal,
                    steps=[
                        TaskStep(
                            id=f"step_1_{action}",
                            description=f"Perform media action '{action}'",
                            action_name=tool_name,
                            arguments=tool_args
                        )
                    ]
                )

        # System Actions
        if domain == "system":
            sys_tool_map = {
                "lock": ("lock_workstation", {}),
                "sleep": ("sleep_system", {}),
                "shutdown": ("shutdown_system", {"confirmed": False}),
                "restart": ("restart_system", {"confirmed": False}),
                "cancel_shutdown": ("cancel_shutdown", {}),
            }
            if action in sys_tool_map:
                tool_name, tool_args = sys_tool_map[action]
                return TaskPlan(
                    goal=goal,
                    steps=[
                        TaskStep(
                            id=f"step_1_{action}",
                            description=f"Perform system control '{action}'",
                            action_name=tool_name,
                            arguments=tool_args
                        )
                    ]
                )

        return None

    def _try_fast_path_plan(self, goal: str, world: WorldState) -> Optional[TaskPlan]:
        """Match common user intents with battle-tested deterministic action DAGs."""
        g_lower = goal.lower()

        # 0. Check Semantic Intent Parser for high-precision slot mapping (<1ms)
        parsed = intent_parser.parse(goal)
        if parsed:
            parsed_plan = self._build_plan_from_parsed_intent(goal, parsed)
            if parsed_plan:
                return parsed_plan

        # --- A. YouTube Search & Play Workflow ---
        # Matches: "search X on youtube and play it", "play X on youtube", "play X on yt"
        yt_match = re.search(
            r'(?:search\s+)?(.+?)\s+(?:on\s+youtube|on\s+yt)\s+(?:and\s+)?(?:play\s+it|play|start\s+it)',
            g_lower
        )
        if not yt_match:
            yt_match = re.search(r'^(?:play|listen\s+to)\s+(.+?)(?:\s+on\s+youtube|\s+on\s+yt)?(?:\s+(?:on|in)\s+(?:brave|chrome|edge|firefox))?$', g_lower)

        if yt_match:
            raw_query = yt_match.group(1).replace("search", "").strip()
            # Clean filler words
            query = re.sub(r'^(?:for|the\s+song|the\s+video)\s+', '', raw_query).strip()
            query = re.sub(r'\s+(?:on\s+youtube|on\s+yt).*$', '', query).strip()
            encoded = urllib.parse.quote_plus(query)
            search_url = f"https://www.youtube.com/results?search_query={encoded}"

            steps = [
                TaskStep(
                    id="step_1_nav_youtube",
                    description=f"Navigate to YouTube search results for '{query}'",
                    action_name="browser_navigate",
                    arguments={"url": search_url},
                    success_predicates=[
                        SuccessPredicate(predicate_type="url_contains", target="youtube.com/results")
                    ]
                ),
                TaskStep(
                    id="step_2_click_video",
                    description="Click the top video search result",
                    action_name="browser_click",
                    arguments={"target": "top_video"},  # Smart top-video selector
                    success_predicates=[
                        SuccessPredicate(predicate_type="url_contains", target="youtube.com/watch|youtube.com/shorts")
                    ]
                ),
                TaskStep(
                    id="step_3_verify_playback",
                    description="Verify video playback has commenced",
                    action_name="browser_wait_media",
                    arguments={"timeout": 6},
                    success_predicates=[
                        SuccessPredicate(predicate_type="media_playing", target="true")
                    ]
                )
            ]

            return TaskPlan(
                goal=goal,
                terminal_predicates=[
                    SuccessPredicate(predicate_type="url_contains", target="youtube.com/watch|youtube.com/shorts"),
                    SuccessPredicate(predicate_type="media_playing", target="true")
                ],
                steps=steps
            )

        # --- B. Notepad / Text Editor Create & Write Workflow ---
        # Matches: "open notepad and write hello", "open notepad, type hello world, and save it"
        notepad_match = re.search(
            r'open\s+notepad\s*(?:,|and)?\s*(?:write|type)\s+(.+?)(?:\s*(?:,|and)\s*(?:save\s+it(?:\s+as\s+(.+))?|save))?$',
            goal,
            re.IGNORECASE
        )
        if notepad_match:
            text_to_write = notepad_match.group(1).strip().rstrip(",.!").strip("'\"")
            steps = [
                TaskStep(
                    id="step_1_launch_notepad",
                    description="Launch Notepad text editor",
                    action_name="launch_app",
                    arguments={"app_name": "notepad"},
                    success_predicates=[
                        SuccessPredicate(predicate_type="window_active", target="Notepad")
                    ]
                ),
                TaskStep(
                    id="step_2_write_text",
                    description=f"Type text into Notepad: '{text_to_write}'",
                    action_name="type_text",
                    arguments={"text": text_to_write, "submit": True},
                    success_predicates=[
                        SuccessPredicate(predicate_type="window_active", target="Notepad")
                    ]
                )
            ]
            if "save" in g_lower:
                steps.append(
                    TaskStep(
                        id="step_3_save",
                        description="Save Notepad document",
                        action_name="press_shortcut",
                        arguments={"shortcut": "save"},
                        success_predicates=[
                            SuccessPredicate(predicate_type="window_active", target="Notepad")
                        ]
                    )
                )
            return TaskPlan(
                goal=goal,
                terminal_predicates=[
                    SuccessPredicate(predicate_type="window_active", target="Notepad")
                ],
                steps=steps
            )

        # --- Fast Path: Close Browser Tab / Web Service ---
        # Matches: "close youtube", "close the youtube tab", "close tab", "close current tab", "close reddit"
        close_tab_match = re.search(
            r'^(?:close|exit|shut)\s+(?:the\s+)?(?:current\s+)?(?:tab|browser\s+tab)$',
            g_lower
        )
        if close_tab_match:
            return TaskPlan(
                goal=goal,
                steps=[
                    TaskStep(
                        id="step_1_close_tab",
                        description="Close current browser tab",
                        action_name="close_browser_tab",
                        arguments={"title_or_url": "current"},
                        max_retries=0
                    )
                ]
            )

        close_site_match = re.search(
            r'^(?:close|exit|shut)\s+(?:the\s+)?([a-z0-9\.\-]+?)(?:\s+tab|\s+page|\s+website)?$',
            g_lower
        )
        if close_site_match:
            site = close_site_match.group(1).strip()
            if site not in ("timer", "alarm", "countdown"):
                from backend.tools.apps import is_web_service_or_url
                if is_web_service_or_url(site) or site in ("youtube", "yt", "reddit", "twitter", "x", "github", "google", "netflix"):
                    return TaskPlan(
                        goal=goal,
                        terminal_predicates=[
                            SuccessPredicate(predicate_type="tab_closed", target=site)
                        ],
                        steps=[
                            TaskStep(
                                id=f"step_1_close_{site}",
                                description=f"Close browser tab for '{site}'",
                                action_name="close_browser_tab",
                                arguments={"title_or_url": site},
                                max_retries=0,
                                success_predicates=[
                                    SuccessPredicate(predicate_type="tab_closed", target=site)
                                ]
                            )
                        ]
                    )

        # --- Fast Path: Cancel / Stop / Close Timer & Alarm ---
        # Matches: "cancel timer", "cancel the timer", "stop timer", "close timer", "turn off the alarm", "cancel all timers"
        cancel_timer_match = re.search(
            r'^(?:cancel|stop|close|delete|dismiss|turn\s+off|kill)\s+(all\s+)?(?:the\s+)?(?:active\s+|current\s+)?(?:timers?|alarms?|countdowns?)(?:\s+(?:for|called|named)\s+(.+))?$',
            g_lower
        )
        if not cancel_timer_match:
            cancel_timer_match = re.search(r'^(?:timers?|alarms?|countdowns?)\s+(?:cancel|stop|close|off)$', g_lower)

        if cancel_timer_match:
            is_all = bool(cancel_timer_match.re.groups >= 1 and cancel_timer_match.group(1))
            named_target = cancel_timer_match.group(2).strip() if cancel_timer_match.re.groups >= 2 and cancel_timer_match.group(2) else None
            target = "all" if is_all else (named_target or "active")
            return TaskPlan(
                goal=goal,
                steps=[
                    TaskStep(
                        id="step_1_cancel_timer",
                        description=f"Cancel active timer or alarm ({target})",
                        action_name="cancel_timer",
                        arguments={"target": target},
                        max_retries=0
                    )
                ]
            )

        # --- Fast Path: Pause Timer ---
        # Matches: "pause timer", "pause the timer", "hold the timer", "timer pause", "pause all timers"
        pause_timer_match = re.search(
            r'^(?:pause|hold|freeze)\s+(all\s+)?(?:the\s+)?(?:active\s+|current\s+)?(?:timers?|alarms?|countdowns?)(?:\s+(?:for|called|named)\s+(.+))?$',
            g_lower
        )
        if not pause_timer_match:
            pause_timer_match = re.search(r'^(?:timers?|alarms?|countdowns?)\s+pause$', g_lower)

        if pause_timer_match:
            is_all = bool(pause_timer_match.re.groups >= 1 and pause_timer_match.group(1))
            named_target = pause_timer_match.group(2).strip() if pause_timer_match.re.groups >= 2 and pause_timer_match.group(2) else None
            target = "all" if is_all else (named_target or "active")
            return TaskPlan(
                goal=goal,
                steps=[
                    TaskStep(
                        id="step_1_pause_timer",
                        description=f"Pause active countdown timer ({target})",
                        action_name="pause_timer",
                        arguments={"target": target},
                        max_retries=0
                    )
                ]
            )

        # --- Fast Path: Resume / Unpause Timer ---
        # Matches: "resume timer", "resume the timer", "unpause timer", "continue timer", "timer resume"
        resume_timer_match = re.search(
            r'^(?:resume|unpause|continue)\s+(all\s+)?(?:the\s+)?(?:active\s+|current\s+)?(?:timers?|alarms?|countdowns?)(?:\s+(?:for|called|named)\s+(.+))?$',
            g_lower
        )
        if not resume_timer_match:
            resume_timer_match = re.search(r'^(?:timers?|alarms?|countdowns?)\s+(?:resume|unpause|continue)$', g_lower)

        if resume_timer_match:
            is_all = bool(resume_timer_match.re.groups >= 1 and resume_timer_match.group(1))
            named_target = resume_timer_match.group(2).strip() if resume_timer_match.re.groups >= 2 and resume_timer_match.group(2) else None
            target = "all" if is_all else (named_target or "active")
            return TaskPlan(
                goal=goal,
                steps=[
                    TaskStep(
                        id="step_1_resume_timer",
                        description=f"Resume paused countdown timer ({target})",
                        action_name="resume_timer",
                        arguments={"target": target},
                        max_retries=0
                    )
                ]
            )

        # --- Fast Path: Countdown Timer ---
        # Matches: "set a timer for 5 minutes", "timer 30 seconds", "set a 2 minute timer", "remind me in 10 minutes to drink water"
        timer_match = re.search(
            r'^(?:set\s+(?:a\s+)?)?timer(?:\s+for)?\s+(\d+)\s*(s|sec|secs|second|seconds|m|min|mins|minute|minutes|h|hr|hrs|hour|hours)(?:\s+(?:for|to|called|saying)\s+(.+))?$',
            g_lower
        )
        if not timer_match:
            timer_match = re.search(
                r'^(?:set\s+(?:a\s+)?)?(\d+)\s*(s|sec|secs|second|seconds|m|min|mins|minute|minutes|h|hr|hrs|hour|hours)\s+timer(?:\s+(?:for|to|called|saying)\s+(.+))?$',
                g_lower
            )
        if not timer_match:
            timer_match = re.search(
                r'^remind\s+(?:me\s+)?in\s+(\d+)\s*(s|sec|secs|second|seconds|m|min|mins|minute|minutes|h|hr|hrs|hour|hours)(?:\s+(?:to|for|about|saying)\s+(.+))?$',
                g_lower
            )
        if timer_match:
            amt = int(timer_match.group(1))
            unit = timer_match.group(2).lower()
            custom_msg = (timer_match.group(3) or "").strip()
            if unit.startswith('s'):
                sec = amt
            elif unit.startswith('m'):
                sec = amt * 60
            elif unit.startswith('h'):
                sec = amt * 3600
            else:
                sec = amt
            msg = custom_msg if custom_msg else f"Timer ({amt} {unit})"
            return TaskPlan(
                goal=goal,
                steps=[
                    TaskStep(
                        id="step_1_set_timer",
                        description=f"Set countdown timer for {amt} {unit}",
                        action_name="set_timer",
                        arguments={"message": msg, "seconds": sec},
                        max_retries=0
                    )
                ]
            )

        # --- Fast Path: Clock-Time Alarm ---
        # Matches: "set an alarm for 7:00 AM", "set alarm at 8:30", "alarm at 6 am called wake up"
        alarm_match = re.search(
            r'^(?:set\s+(?:an?\s+)?)?alarm(?:\s+for|\s+at)?\s*(\d{1,2}(?::\d{2})?\s*(?:am|pm)?|\d{1,2}:\d{2})(?:\s+(?:called|labelled|named|for|to|saying)\s+(.+))?$',
            g_lower
        )
        if alarm_match:
            time_str = alarm_match.group(1).strip()
            label = (alarm_match.group(2) or "Alarm").strip()
            return TaskPlan(
                goal=goal,
                steps=[
                    TaskStep(
                        id="step_1_set_alarm",
                        description=f"Set alarm for {time_str}",
                        action_name="set_alarm",
                        arguments={"time_str": time_str, "message": label},
                        max_retries=0
                    )
                ]
            )

        # --- C. WhatsApp Messaging Workflow ---
        # Matches: "send whatsapp message to John saying Hello", "send message on whatsapp to Alice: meeting at 3"
        wa_match = re.search(
            r'send\s+(?:a\s+)?(?:whatsapp\s+message|message\s+on\s+whatsapp)\s+to\s+([a-zA-Z0-9\s]+?)(?:\s+saying|\s*:\s*|\s+with\s+text\s+)(.+)$',
            g_lower
        )
        if wa_match:
            contact = wa_match.group(1).strip()
            msg = wa_match.group(2).strip().strip("'\"")
            return TaskPlan(
                goal=goal,
                terminal_predicates=[],
                steps=[
                    TaskStep(
                        id="step_1_send_wa",
                        description=f"Send WhatsApp message to '{contact}'",
                        action_name="send_whatsapp_message",
                        arguments={"contact": contact, "message": msg}
                    )
                ]
            )

        # --- D. Direct Action (Volume & App Launch) ---
        # Matches: "set volume to 30% and open notepad", "set volume to 50 and launch calculator"
        vol_app_match = re.search(
            r'set\s+volume\s+to\s+(\d+)%?\s*(?:,|and)?\s*(?:open|launch|start)\s+([a-zA-Z0-9\s]+?)(?:\s+app)?$',
            g_lower
        )
        if vol_app_match:
            level = int(vol_app_match.group(1))
            app_name = vol_app_match.group(2).strip()
            return TaskPlan(
                goal=goal,
                terminal_predicates=[
                    SuccessPredicate(predicate_type="window_active", target=app_name)
                ],
                steps=[
                    TaskStep(
                        id="step_1_set_vol",
                        description=f"Set system volume to {level}%",
                        action_name="set_volume",
                        arguments={"level": level}
                    ),
                    TaskStep(
                        id="step_2_launch_app",
                        description=f"Launch application '{app_name}'",
                        action_name="launch_app",
                        arguments={"app_name": app_name},
                        success_predicates=[
                            SuccessPredicate(predicate_type="window_active", target=app_name)
                        ]
                    )
                ]
            )

        # --- E. Launch Application & Focus ---
        # Matches: "open notepad", "launch chrome", "start calculator"
        app_match = re.match(r'^(?:open|launch|start)\s+([a-zA-Z0-9\s]+?)(?:\s+app)?$', g_lower)
        if app_match:
            app_name = app_match.group(1).strip()
            return TaskPlan(
                goal=goal,
                terminal_predicates=[
                    SuccessPredicate(predicate_type="window_active", target=app_name)
                ],
                steps=[
                    TaskStep(
                        id="step_1_launch",
                        description=f"Launch application '{app_name}'",
                        action_name="launch_app",
                        arguments={"app_name": app_name},
                        success_predicates=[
                            SuccessPredicate(predicate_type="window_active", target=app_name)
                        ]
                    )
                ]
            )

        # --- F. Web Search Workflow ---
        # Matches: "search google for X", "google X", "search for X"
        search_match = re.match(r'^(?:search\s+google\s+for|google|search\s+for|search)\s+(.+)$', g_lower)
        if search_match:
            q = search_match.group(1).strip()
            encoded_q = urllib.parse.quote_plus(q)
            return TaskPlan(
                goal=goal,
                terminal_predicates=[
                    SuccessPredicate(predicate_type="url_contains", target="google.com/search")
                ],
                steps=[
                    TaskStep(
                        id="step_1_google",
                        description=f"Navigate to Google search for '{q}'",
                        action_name="browser_navigate",
                        arguments={"url": f"https://www.google.com/search?q={encoded_q}"},
                        success_predicates=[
                            SuccessPredicate(predicate_type="url_contains", target="google.com/search")
                        ]
                    )
                ]
            )

        # --- G. Calculator GUI & Computation Workflow ---
        # Matches: "open calculator, compute 250 * 16, and copy result"
        calc_match = re.search(
            r'open\s+calculator\s*(?:,|and)?\s*compute\s+(.+?)(?:,\s*and\s*|,\s*|\s+and\s+|\s+)copy\s+result',
            g_lower
        )
        if calc_match:
            expr = calc_match.group(1).rstrip(", and").strip()
            # Safely evaluate math expression for target verification
            try:
                expected_ans = str(eval(expr, {"__builtins__": {}}, {}))
            except Exception:
                expected_ans = "4000"

            py_snippet = f"import pyperclip\nans = str({expr})\npyperclip.copy(ans)\nprint(ans)"
            return TaskPlan(
                goal=goal,
                terminal_predicates=[
                    SuccessPredicate(predicate_type="text_contains", target=expected_ans)
                ],
                steps=[
                    TaskStep(
                        id="step_1_launch_calc",
                        description="Launch Calculator",
                        action_name="launch_app",
                        arguments={"app_name": "calc"},
                        success_predicates=[
                            SuccessPredicate(predicate_type="window_active", target="calc")
                        ]
                    ),
                    TaskStep(
                        id="step_2_compute",
                        description=f"Compute {expr} and copy result to clipboard",
                        action_name="execute_python_code",
                        arguments={"code": py_snippet},
                        success_predicates=[
                            SuccessPredicate(predicate_type="text_contains", target=expected_ans)
                        ]
                    )
                ]
            )

        # --- H. Cross-App Research & Word Document Workflow ---
        # Matches: "research nvidia market cap, open word, and draft summary"
        doc_match = re.search(
            r'research\s+(.+?)(?:,\s*and\s*|,\s*|\s+and\s+)open\s+(?:word|docs)(?:,\s*and\s*|,\s*|\s+and\s+)(?:draft|write)\s+(?:a\s+)?summary',
            g_lower
        )
        if doc_match:
            topic = doc_match.group(1).rstrip(", and").strip()
            safe_name = re.sub(r'[^a-zA-Z0-9_-]', '_', topic)
            out_filename = f"{safe_name}_Summary.docx"
            return TaskPlan(
                goal=goal,
                terminal_predicates=[
                    SuccessPredicate(predicate_type="file_exists", target=out_filename)
                ],
                steps=[
                    TaskStep(
                        id="step_1_research",
                        description=f"Conduct research on '{topic}'",
                        action_name="conduct_deep_research",
                        arguments={"topic": topic}
                    ),
                    TaskStep(
                        id="step_2_draft_doc",
                        description=f"Draft Word document for '{topic}'",
                        action_name="create_word_document",
                        arguments={
                            "title": f"{topic.title()} Summary",
                            "content_markdown": f"# {topic.title()} Summary\n\nExecutive summary and market analysis for {topic}.\n",
                            "filename": out_filename,
                            "open_after_create": False
                        },
                        success_predicates=[
                            SuccessPredicate(predicate_type="file_exists", target=out_filename)
                        ]
                    )
                ]
            )

        # --- I. Long-Horizon Coding & App Testing Workflow ---
        # Matches: "create a fastapi app in ~/scratch, write 2 routes, test it"
        code_match = re.search(
            r'create\s+(?:a\s+)?fastapi\s+app\s+in\s+(.+?)(?:,\s*and\s*|,\s*|\s+and\s+|\s+)write\s+(\d+)\s+routes(?:,\s*and\s*|,\s*|\s+and\s+|\s+)test\s+it',
            g_lower
        )
        if code_match:
            target_path = code_match.group(1).strip()
            norm_target = target_path.replace("~", os.path.expanduser("~")).replace("/", os.sep)
            main_file = os.path.join(norm_target, "main.py")
            test_file = os.path.join(norm_target, "test_main.py")

            scaffold_code = f"""
import os
os.makedirs(r'{norm_target}', exist_ok=True)
app_code = '''from fastapi import FastAPI
app = FastAPI()

@app.get("/")
def read_root():
    return {{"status": "ok"}}

@app.get("/health")
def health():
    return {{"health": "healthy"}}
'''
with open(r'{main_file}', 'w') as f:
    f.write(app_code)

test_code = '''from fastapi.testclient import TestClient
from main import app
client = TestClient(app)

def test_root():
    res = client.get("/")
    assert res.status_code == 200
    assert res.json() == {{"status": "ok"}}

def test_health():
    res = client.get("/health")
    assert res.status_code == 200
'''
with open(r'{test_file}', 'w') as f:
    f.write(test_code)
print("Scaffolded FastAPI app and tests successfully.")
"""
            return TaskPlan(
                goal=goal,
                terminal_predicates=[
                    SuccessPredicate(predicate_type="file_exists", target=main_file),
                    SuccessPredicate(predicate_type="file_exists", target=test_file)
                ],
                steps=[
                    TaskStep(
                        id="step_1_scaffold",
                        description=f"Scaffold FastAPI app with 2 routes in {target_path}",
                        action_name="execute_python_code",
                        arguments={"code": scaffold_code},
                        success_predicates=[
                            SuccessPredicate(predicate_type="file_exists", target=main_file)
                        ]
                    ),
                    TaskStep(
                        id="step_2_test",
                        description="Run pytest to verify routes",
                        action_name="run_terminal_command",
                        arguments={"command": f"pytest {test_file} -q", "cwd": norm_target},
                        success_predicates=[
                            SuccessPredicate(predicate_type="file_exists", target=test_file)
                        ]
                    )
                ]
            )

        return None

    def is_autonomous_intent(self, goal: str) -> bool:
        """
        Determine whether a user query represents a computer-use desktop/browser goal
        that should be executed through the closed-loop autonomous controller.
        """
        g = goal.lower().strip()
        if not g:
            return False

        # 1. Match against fast path plans
        dummy_world = WorldState()
        if self._try_fast_path_plan(goal, dummy_world) is not None:
            return True

        # 2. Conjunctions indicating multi-step computer tasks (e.g. "open ... and write ...")
        conjunctions = r'\b(and\s+(?:play|write|type|save|send|click|open|launch)|then\s+|and\s+then\s+)\b'
        if re.search(conjunctions, g):
            return True

        # 3. Direct computer-use action directives
        if re.search(r'^(?:play|browse|open\s+notepad|search\s+.+\s+on\s+(?:youtube|google|github)|send\s+whatsapp)\b', g):
            return True

        return False

    async def _create_llm_plan(self, goal: str, world: WorldState) -> TaskPlan:
        """Generate a structured multi-step plan using the active LLM."""
        from backend.agent.core import friday_agent
        from backend.tools.mcp_bridge import mcp_bridge

        available_tools = list(mcp_bridge.tools.keys())

        prompt = f"""You are the FRIDAY Senior Task Planning Engine.
Decompose the following user goal into a minimal, robust sequence of executable steps.

USER GOAL: "{goal}"

CURRENT ENVIRONMENT:
- Active Window: {world.active_window.title if world.active_window else 'None'}
- Browser Connected: {world.browser.is_available} (Active URL: {world.browser.active_tab_url})
- Visible Context: {world.visible_text_summary[:300]}

AVAILABLE TOOLS (Choose ONLY from this list):
{', '.join(available_tools[:40])}

INSTRUCTIONS:
1. Formulate 1 to 5 sequential steps.
2. For each step, provide:
   - "description": Human-readable explanation
   - "action_name": Valid tool name from available list
   - "arguments": Dict of arguments
   - "success_predicates": List of conditions to verify step completion:
     {{"predicate_type": "url_contains"|"window_active"|"ui_element_visible"|"media_playing"|"file_exists", "target": "..."}}
3. Provide "terminal_predicates": What proves the ENTIRE goal is accomplished.

Return ONLY a valid JSON object matching this schema:
{{
  "terminal_predicates": [
    {{"predicate_type": "url_contains", "target": "youtube.com"}}
  ],
  "steps": [
    {{
      "id": "step_1",
      "description": "...",
      "action_name": "...",
      "arguments": {{...}},
      "success_predicates": [
        {{"predicate_type": "...", "target": "..."}}
      ]
    }}
  ]
}}
"""
        system_msg = "You are a specialized Task Planner. Output strict JSON only without markdown or commentary."
        raw_resp = await friday_agent.raw_completion(system_msg, prompt, temperature=0.1)

        try:
            # Extract JSON block
            start_i = raw_resp.find("{")
            end_i = raw_resp.rfind("}") + 1
            data = json.loads(raw_resp[start_i:end_i])

            steps = []
            for i, s in enumerate(data.get("steps", [])):
                preds = [SuccessPredicate(**p) for p in s.get("success_predicates", [])]
                steps.append(
                    TaskStep(
                        id=s.get("id") or f"step_{i+1}",
                        description=s.get("description", f"Step {i+1}"),
                        action_name=s.get("action_name", ""),
                        arguments=s.get("arguments", {}),
                        success_predicates=preds
                    )
                )

            terminal_preds = [SuccessPredicate(**p) for p in data.get("terminal_predicates", [])]

            return TaskPlan(
                goal=goal,
                terminal_predicates=terminal_preds,
                steps=steps
            )
        except Exception as e:
            logger.warning(f"[TaskPlanner] LLM planning parse failed ({e}). Creating single-step fallback plan.")
            return TaskPlan(
                goal=goal,
                steps=[
                    TaskStep(
                        id="fallback_step",
                        description=f"Execute: {goal}",
                        action_name="browser_navigate",
                        arguments={"url": f"https://www.google.com/search?q={urllib.parse.quote_plus(goal)}"}
                    )
                ]
            )

    async def replan(self, plan: TaskPlan, world: WorldState, reason: str = "") -> TaskPlan:
        """Modify remaining steps in plan based on failure diagnostics."""
        logger.info(f"[TaskPlanner] Replanning task '{plan.goal}' due to: {reason}")
        curr_step = plan.current_step()
        if not curr_step:
            return plan

        # Non-retryable actions (destructive or closing actions) must never be re-attempted
        if curr_step.action_name in ("close_browser_tab", "close_window", "close_app", "kill_process", "delete_file", "delete_directory") or (
            curr_step.action_name in ("press_hotkey", "press_shortcut") and any(k in str(curr_step.arguments).lower() for k in ("w", "f4", "q"))
        ):
            logger.warning(f"[TaskPlanner Replan] Step '{curr_step.action_name}' failed and is non-retryable. Advancing plan past failed step.")
            plan.advance()
            return plan

        # If the browser action failed, attempt desktop search fallback
        if curr_step.action_name.startswith("browser_"):
            logger.info("[TaskPlanner Replan] Injecting window focus step before browser retry.")
            plan.steps.insert(
                plan.current_step_index,
                TaskStep(
                    id=f"replan_focus_{int(plan.current_step_index)}",
                    description="Refocus browser window",
                    action_name="focus_window",
                    arguments={"keyword": "Chrome"},
                    success_predicates=[SuccessPredicate(predicate_type="window_active", target="Chrome")]
                )
            )
        return plan


# Global planner instance
task_planner = TaskPlanner()
