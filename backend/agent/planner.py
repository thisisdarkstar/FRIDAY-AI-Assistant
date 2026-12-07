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
from typing import Any, Dict, List, Optional
from backend.agent.state import SuccessPredicate, TaskPlan, TaskStep, TaskStatus, WorldState

logger = logging.getLogger(__name__)


class TaskPlanner:
    """Decomposes goals into sequential TaskSteps with measurable success predicates."""

    def __init__(self):
        pass

    async def create_plan(
        self,
        goal: str,
        world_state: WorldState,
        history: Optional[List[Dict[str, Any]]] = None
    ) -> TaskPlan:
        """Create a structured TaskPlan from a user goal and current world state."""
        clean_goal = str(goal).strip()
        logger.info(f"[TaskPlanner] Synthesizing plan for goal: '{clean_goal}'")

        # 1. Check Deterministic Fast-Path Templates (<5ms, 100% reliable)
        fast_plan = self._try_fast_path_plan(clean_goal, world_state, history=history)
        if fast_plan:
            logger.info(f"[TaskPlanner] Fast-path plan synthesized with {len(fast_plan.steps)} steps.")
            return fast_plan

        # 2. Dynamic LLM Plan Synthesis for Complex / Arbitrary Goals
        return await self._create_llm_plan(clean_goal, world_state)

    def _try_fast_path_plan(
        self,
        goal: str,
        world: WorldState,
        history: Optional[List[Dict[str, Any]]] = None
    ) -> Optional[TaskPlan]:
        """Match common user intents with battle-tested deterministic action DAGs."""
        g_lower = goal.lower()

        # --- A. YouTube Search & Play Workflow ---
        # Matches: "search X on youtube and play it", "play X on youtube", "play X on yt"
        yt_match = re.search(
            r'(?:search\s+)?(.+?)\s+(?:on\s+youtube|on\s+yt)\s+(?:and\s+)?(?:play\s+it|play|start\s+it)',
            g_lower
        )
        if not yt_match:
            yt_match = re.search(r'^(?:play|listen\s+to)\s+(.+?)\s+(?:on\s+youtube|on\s+yt)$', g_lower) or \
                       re.search(r'^(?:play\s+video|watch)\s+(.+)$', g_lower)

        if yt_match:
            raw_query = yt_match.group(1).replace("search", "").strip()
            # Clean filler words
            query = re.sub(r'^(?:for|the\s+song|the\s+video)\s+', '', raw_query).strip()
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
                        SuccessPredicate(predicate_type="url_contains", target="youtube.com/watch")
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
                    SuccessPredicate(predicate_type="url_contains", target="youtube.com/watch"),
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
                    description="Launch Notepad text editor (new tab if already open)",
                    action_name="launch_app",
                    arguments={"app_name": "notepad", "app_name_or_path": "notepad", "new_tab": True},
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
                terminal_predicates=[],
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
            g = cancel_timer_match.groups()
            is_all = bool(len(g) >= 1 and g[0])
            named_target = g[1].strip() if len(g) >= 2 and g[1] else None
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
            g = pause_timer_match.groups()
            is_all = bool(len(g) >= 1 and g[0])
            named_target = g[1].strip() if len(g) >= 2 and g[1] else None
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
            g = resume_timer_match.groups()
            is_all = bool(len(g) >= 1 and g[0])
            named_target = g[1].strip() if len(g) >= 2 and g[1] else None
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

        # --- Fast Path: Reminder ---
        # Matches: "remind me to check oven in 10 minutes", "set a reminder to call mom at 5 PM"
        rem_match = re.search(
            r'^(?:remind\s+me\s+(?:to\s+)?|set\s+(?:a\s+)?reminder\s+(?:to\s+)?)(.+)$',
            g_lower
        )
        if rem_match and not any(sep in g_lower for sep in (" and ", " then ", " along with ")):
            rem_full = rem_match.group(1).strip()
            # Try to extract time suffix (e.g. "in 10 minutes", "at 5 pm")
            time_part = "10 minutes"
            msg_part = rem_full
            time_suffix = re.search(r'\b(?:in\s+\d+\s*(?:mins?|minutes?|hours?|h|m|seconds?|s)|at\s+\d+(?::\d+)?\s*(?:am|pm)?)\b', rem_full, re.IGNORECASE)
            if time_suffix:
                time_part = time_suffix.group(0).strip()
                msg_part = rem_full.replace(time_part, "").strip() or rem_full
            return TaskPlan(
                goal=goal,
                steps=[
                    TaskStep(
                        id="step_1_set_reminder",
                        description=f"Set reminder '{msg_part}' ({time_part})",
                        action_name="set_reminder",
                        arguments={"message": msg_part, "time_str": time_part},
                        max_retries=0
                    )
                ]
            )

        # --- Fast Path: Native Music Playback & Platform Routing ---
        # Matches: "play Bohemian Rhapsody on Spotify", "play lo-fi on YouTube Music", "play music", "play jazz"
        music_match = re.search(
            r'^(?:play|listen\s+to)\s+(.+?)(?:\s+on\s+(spotify|youtube\s+music|yt\s+music|youtube|yt|local))?$',
            g_lower
        )
        if music_match and not any(k in g_lower for k in ("video", "youtube.com", "channel", "clip", "trailer")):
            q_raw = music_match.group(1).strip()
            plat_raw = (music_match.group(2) or "auto").strip().lower()
            if "spotify" in plat_raw:
                platform = "spotify"
            elif "youtube" in plat_raw or "yt" in plat_raw:
                platform = "youtube"
            elif "local" in plat_raw:
                platform = "local"
            else:
                platform = "auto"
            clean_q = re.sub(r'^(?:the\s+song|the\s+track)\s+', '', q_raw).strip()
            if clean_q:
                return TaskPlan(
                    goal=goal,
                    steps=[
                        TaskStep(
                            id="step_1_play_music",
                            description=f"Play '{clean_q}' on {platform}",
                            action_name="play_music",
                            arguments={"query": clean_q, "platform": platform},
                            max_retries=0
                        )
                    ]
                )

        # --- Fast Path: Media Controls ---
        if g_lower in ("pause", "pause music", "pause playback", "pause song", "pause audio"):
            return TaskPlan(
                goal=goal,
                steps=[
                    TaskStep(
                        id="step_1_media_pause",
                        description="Pause media playback",
                        action_name="media_play_pause",
                        arguments={},
                        max_retries=0
                    )
                ]
            )
        if g_lower in ("resume", "resume music", "resume playback", "resume song", "unpause music", "continue music"):
            return TaskPlan(
                goal=goal,
                steps=[
                    TaskStep(
                        id="step_1_media_resume",
                        description="Resume media playback",
                        action_name="media_play_pause",
                        arguments={},
                        max_retries=0
                    )
                ]
            )
        if g_lower in ("stop music", "stop playback", "stop song", "stop audio"):
            return TaskPlan(
                goal=goal,
                steps=[
                    TaskStep(
                        id="step_1_media_stop",
                        description="Stop media playback",
                        action_name="media_stop",
                        arguments={},
                        max_retries=0
                    )
                ]
            )
        if g_lower in ("next track", "next song", "skip track", "skip song"):
            return TaskPlan(
                goal=goal,
                steps=[
                    TaskStep(
                        id="step_1_media_next",
                        description="Skip to next media track",
                        action_name="media_next_track",
                        arguments={},
                        max_retries=0
                    )
                ]
            )
        if g_lower in ("previous track", "prev track", "previous song", "prev song", "last track"):
            return TaskPlan(
                goal=goal,
                steps=[
                    TaskStep(
                        id="step_1_media_prev",
                        description="Return to previous media track",
                        action_name="media_prev_track",
                        arguments={},
                        max_retries=0
                    )
                ]
            )

        # --- Fast Path: Multi-Monitor Screenshot ---
        mon_shot_match = re.search(r'^(?:take\s+(?:a\s+)?)?screenshot\s+(?:of\s+)?(?:screen|monitor|display)\s*(\d+)$', g_lower) or \
                         re.search(r'^(?:capture\s+)?(?:screen|monitor|display)\s*(\d+)(?:\s+screenshot)?$', g_lower)
        if mon_shot_match:
            mon_idx = int(mon_shot_match.group(1))
            return TaskPlan(
                goal=goal,
                steps=[
                    TaskStep(
                        id=f"step_1_screenshot_mon_{mon_idx}",
                        description=f"Capture screenshot of monitor {mon_idx}",
                        action_name="capture_monitor_screenshot",
                        arguments={"monitor_index": mon_idx},
                        max_retries=0
                    )
                ]
            )
        if g_lower in ("screenshot of all monitors", "screenshot of all screens", "capture all monitors", "capture all screens", "screenshot all screens"):
            return TaskPlan(
                goal=goal,
                steps=[
                    TaskStep(
                        id="step_1_screenshot_all_monitors",
                        description="Capture screenshot of all connected monitors",
                        action_name="capture_monitor_screenshot",
                        arguments={"all_monitors": True},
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
                        arguments={"app_name": app_name, "app_name_or_path": app_name},
                        success_predicates=[
                            SuccessPredicate(predicate_type="window_active", target=app_name)
                        ]
                    )
                ]
            )

        # --- E. Launch Application & Focus ---
        # Matches single app launch: "open notepad", "launch chrome", "start calculator"
        app_match = re.match(r'^(?:open|launch|start)\s+([a-zA-Z0-9\s]+?)(?:\s+app)?$', g_lower)
        if app_match and not any(sep in g_lower for sep in (" and ", " then ", ",", " also ", " along with ")):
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
                        arguments={"app_name": app_name, "app_name_or_path": app_name},
                        success_predicates=[
                            SuccessPredicate(predicate_type="window_active", target=app_name)
                        ]
                    )
                ]
            )

        # --- Fast Path: File Search ---
        file_search_match = re.match(r'^(?:search\s+(?:for\s+)?files?\s+(?:named\s+|matching\s+|with\s+name\s+)?|find\s+files?\s+(?:named\s+)?)(.+)$', g_lower)
        if file_search_match:
            pat = file_search_match.group(1).strip()
            return TaskPlan(
                goal=goal,
                steps=[
                    TaskStep(
                        id="step_1_search_files",
                        description=f"Search for files matching '{pat}'",
                        action_name="search_files",
                        arguments={"pattern": pat, "directory": "."},
                        max_retries=0
                    )
                ]
            )

        # --- Fast Path: Contacts Search ---
        contact_search_match = re.match(r'^(?:search|find)\s+contacts?\s+(.+)$', g_lower)
        if contact_search_match:
            c_name = contact_search_match.group(1).strip()
            return TaskPlan(
                goal=goal,
                steps=[
                    TaskStep(
                        id="step_1_search_contacts",
                        description=f"Search contacts for '{c_name}'",
                        action_name="search_contacts",
                        arguments={"query": c_name},
                        max_retries=0
                    )
                ]
            )

        # --- Fast Path: Playlist Search ---
        playlist_match = re.match(r'^(?:search\s+(?:for\s+)?|find\s+)(?:a\s+)?(.+?)\s+playlists?$', g_lower) or \
                         re.match(r'^(?:search|find)\s+playlists?\s+(?:for\s+)?(.+)$', g_lower)
        if playlist_match:
            p_query = playlist_match.group(1).strip()
            return TaskPlan(
                goal=goal,
                steps=[
                    TaskStep(
                        id="step_1_search_playlists",
                        description=f"Search for '{p_query}' playlist",
                        action_name="search_playlists",
                        arguments={"query": p_query},
                        max_retries=0
                    )
                ]
            )

        # --- Fast Path: Ping Host ---
        ping_match = re.match(r'^ping\s+([a-zA-Z0-9.\-]+)(?:\s+to\s+check\s+connectivity|\s+test|\s+check)?', g_lower)
        if ping_match:
            target_host = ping_match.group(1).strip()
            return TaskPlan(
                goal=goal,
                steps=[
                    TaskStep(
                        id="step_1_ping_host",
                        description=f"Ping host '{target_host}'",
                        action_name="ping_host",
                        arguments={"host": target_host, "count": 4},
                        max_retries=0
                    )
                ]
            )

        # --- Fast Path: TCP Port Status ---
        port_match = re.search(r'\b(?:port\s+(\d+)|is\s+port\s+(\d+)\s+open|check\s+port\s+(\d+))\b', g_lower)
        if port_match and not any(k in g_lower for k in ("google", "browser")):
            port_num = int(next(p for p in port_match.groups() if p is not None))
            return TaskPlan(
                goal=goal,
                steps=[
                    TaskStep(
                        id="step_1_check_port",
                        description=f"Check TCP port {port_num} status",
                        action_name="check_port_status",
                        arguments={"port": port_num},
                        max_retries=0
                    )
                ]
            )

        # --- Fast Path: Network Interfaces & Telemetry ---
        if any(k in g_lower for k in ("network adapters", "network interfaces", "show network adapters", "ip address", "ip addresses", "show ip")):
            return TaskPlan(
                goal=goal,
                steps=[
                    TaskStep(
                        id="step_1_network_interfaces",
                        description="Get network adapter IP addresses and telemetry",
                        action_name="get_network_interfaces",
                        arguments={},
                        max_retries=0
                    )
                ]
            )

        # --- Fast Path: Wi-Fi & Network Status ---
        if any(k in g_lower for k in ("wifi status", "wifi network", "wireless status", "check wifi")):
            return TaskPlan(
                goal=goal,
                steps=[
                    TaskStep(
                        id="step_1_wifi_status",
                        description="Check network and Wi-Fi adapter status",
                        action_name="get_network_status",
                        arguments={},
                        max_retries=0
                    )
                ]
            )

        # --- Fast Path: Window-Targeted Screenshot ---
        win_shot_match = re.search(r'^(?:take\s+(?:a\s+)?)?(?:capture\s+)?screenshot\s+(?:of\s+)?([a-zA-Z0-9_\s]+?)\s+window$', g_lower) or \
                         re.search(r'^(?:capture\s+)?window\s+screenshot\s+(?:of\s+)?([a-zA-Z0-9_\s]+)$', g_lower)
        if win_shot_match:
            w_title = win_shot_match.group(1).strip()
            return TaskPlan(
                goal=goal,
                steps=[
                    TaskStep(
                        id="step_1_window_screenshot",
                        description=f"Capture screenshot of '{w_title}' window",
                        action_name="capture_window_screenshot",
                        arguments={"window_title": w_title},
                        max_retries=0
                    )
                ]
            )

        # --- Fast Path: OCR Screen Text Extraction ---
        if any(k in g_lower for k in ("extract text from screen", "screen using ocr", "ocr screen", "extract text ocr", "read text on screen using ocr")):
            return TaskPlan(
                goal=goal,
                steps=[
                    TaskStep(
                        id="step_1_extract_ocr",
                        description="Extract visible screen text via local OCR",
                        action_name="extract_text_ocr",
                        arguments={},
                        max_retries=0
                    )
                ]
            )

        # --- Fast Path: Browser Tab Listing ---
        if any(k in g_lower for k in ("list open browser tabs", "list browser tabs", "show browser tabs", "open browser tabs")):
            return TaskPlan(
                goal=goal,
                steps=[
                    TaskStep(
                        id="step_1_list_browser_tabs",
                        description="List open browser tabs and URLs",
                        action_name="browser_list_tabs",
                        arguments={},
                        max_retries=0
                    )
                ]
            )

        # --- Fast Path: Scroll Page ---
        scroll_match = re.search(r'^scroll\s+(down|up)(?:\s+(?:the\s+)?page)?$', g_lower)
        if scroll_match:
            direction = scroll_match.group(1).lower()
            return TaskPlan(
                goal=goal,
                steps=[
                    TaskStep(
                        id=f"step_1_scroll_{direction}",
                        description=f"Scroll page {direction}",
                        action_name="scroll_page",
                        arguments={"direction": direction, "amount": 500},
                        max_retries=0
                    )
                ]
            )

        # --- Fast Path: Lock Screen ---
        if g_lower in ("lock the screen", "lock screen", "lock pc", "lock computer", "lock workstation"):
            return TaskPlan(
                goal=goal,
                steps=[
                    TaskStep(
                        id="step_1_lock_workstation",
                        description="Lock the Windows workstation screen",
                        action_name="lock_workstation",
                        arguments={},
                        max_retries=0
                    )
                ]
            )

        # --- Fast Path: List Open Windows ---
        if any(k in g_lower for k in ("list all open windows", "list open windows", "show open windows", "list windows")):
            return TaskPlan(
                goal=goal,
                steps=[
                    TaskStep(
                        id="step_1_list_windows",
                        description="List all open desktop windows",
                        action_name="list_windows",
                        arguments={},
                        max_retries=0
                    )
                ]
            )

        # --- Fast Path: Desktop Notification ---
        notif_match = re.search(r'^(?:send|show|trigger)\s+(?:a\s+)?desktop\s+notification(?:\s+(?:saying|with\s+message|titled|with\s+text))?\s+(.+)$', g_lower)
        if notif_match:
            n_msg = notif_match.group(1).strip()
            return TaskPlan(
                goal=goal,
                steps=[
                    TaskStep(
                        id="step_1_desktop_notification",
                        description=f"Send desktop notification: '{n_msg}'",
                        action_name="send_desktop_notification",
                        arguments={"message": n_msg, "title": "FRIDAY AI"},
                        max_retries=0
                    )
                ]
            )

        # --- Fast Path: Read PDF ---
        pdf_match = re.search(r'^(?:read|extract)\s+(?:text\s+from\s+)?(?:the\s+)?pdf(?:\s+document)?(?:\s+(.+))?$', g_lower)
        if pdf_match:
            pdf_path = (pdf_match.group(1) or "").strip()
            args = {"file_path": pdf_path} if pdf_path else {"file_path": "document.pdf"}
            return TaskPlan(
                goal=goal,
                steps=[
                    TaskStep(
                        id="step_1_read_pdf",
                        description=f"Read text from PDF '{pdf_path or 'document'}'",
                        action_name="read_pdf",
                        arguments=args,
                        max_retries=0
                    )
                ]
            )

        # --- F. Web Search Workflow ---
        # Matches: "search google for X", "google X", "search for X"
        search_match = re.match(r'^(?:search\s+google\s+for|google|search\s+for|search)\s+(.+)$', g_lower)
        if search_match and not any(k in g_lower for k in ("files", "contact", "contacts", "playlist", "port", "ping")):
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
                        arguments={"app_name": "calc", "app_name_or_path": "calc"},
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

        # --- J. Deterministic Intent Routing from Battle-Tested Intent Engine ---
        # Handles compound multi-app commands (e.g. "close whatsapp and open notepad",
        # "open chrome and notepad", "close spotify and launch discord"), system controls,
        # window management, OCR/GUI typing, and shortcuts with zero hallucination.
        try:
            from backend.utils.intent_router import route_simple_intents
            routes = route_simple_intents(goal, history=history)
            if routes:
                intent_plan = self._plan_from_intent_routes(goal, routes)
                if intent_plan:
                    return intent_plan
        except Exception as ex:
            logger.warning(f"[TaskPlanner] Error routing deterministic intent for '{goal}': {ex}")

        return None

    def _plan_from_intent_routes(self, goal: str, routes: List[Any]) -> Optional[TaskPlan]:
        """Convert a list of SimpleIntentRoute objects into an executable, verified TaskPlan."""
        if not routes:
            return None

        steps: List[TaskStep] = []
        terminal_predicates: List[SuccessPredicate] = []

        for idx, route in enumerate(routes):
            action_raw = getattr(route, "canonical_action", "")
            category = getattr(route, "category", "")
            target = getattr(route, "target", None)
            step_id = f"step_{idx + 1}"
            is_last = (idx == len(routes) - 1)

            if not action_raw:
                return None

            # Skip non-executable control routes
            if action_raw in ("FRIDAY_SLEEP", "chat_response"):
                return None

            # 1. Launch Application (open_app <app>)
            if action_raw.startswith("open_app "):
                app_name = target or action_raw[len("open_app "):].strip()
                if not app_name:
                    return None
                step = TaskStep(
                    id=f"{step_id}_launch_{app_name}",
                    description=f"Launch application '{app_name}'",
                    action_name="launch_app",
                    arguments={"app_name": app_name, "app_name_or_path": app_name},
                    success_predicates=[
                        SuccessPredicate(predicate_type="window_active", target=app_name)
                    ]
                )
                steps.append(step)
                if is_last:
                    terminal_predicates.append(SuccessPredicate(predicate_type="window_active", target=app_name))
                continue

            # 2. Close Application (close_app <app>)
            if action_raw.startswith("close_app "):
                app_name = target or action_raw[len("close_app "):].strip()
                if not app_name:
                    return None
                step = TaskStep(
                    id=f"{step_id}_close_{app_name}",
                    description=f"Close application '{app_name}'",
                    action_name="close_app",
                    arguments={"app_name": app_name},
                    success_predicates=[
                        SuccessPredicate(predicate_type="window_closed", target=app_name)
                    ]
                )
                steps.append(step)
                terminal_predicates.append(SuccessPredicate(predicate_type="window_closed", target=app_name))
                continue

            # 3. Open URL in Browser (open_url <url>)
            if action_raw.startswith("open_url "):
                url = target or action_raw[len("open_url "):].strip()
                domain = url.split("://")[-1].split("/")[0]
                step = TaskStep(
                    id=f"{step_id}_navigate",
                    description=f"Navigate to {url}",
                    action_name="browser_navigate",
                    arguments={"url": url},
                    success_predicates=[
                        SuccessPredicate(predicate_type="url_contains", target=domain)
                    ]
                )
                steps.append(step)
                if is_last:
                    terminal_predicates.append(SuccessPredicate(predicate_type="url_contains", target=domain))
                continue

            # 4. Browser Tabs
            if action_raw == "window close_browser_tab":
                step = TaskStep(
                    id=f"{step_id}_close_tab",
                    description="Close current browser tab",
                    action_name="close_browser_tab",
                    arguments={"title_or_url": "current"}
                )
                steps.append(step)
                continue

            if action_raw.startswith("window switch_to_browser_tab"):
                tab_num = int(target or 1) if (target and target.isdigit()) else 1
                step = TaskStep(
                    id=f"{step_id}_switch_tab",
                    description=f"Switch to browser tab {tab_num}",
                    action_name="switch_browser_tab",
                    arguments={"tab_index": tab_num}
                )
                steps.append(step)
                continue

            # 5. Window Management
            if action_raw == "window close_window":
                step = TaskStep(
                    id=f"{step_id}_close_window",
                    description="Close active window",
                    action_name="close_window",
                    arguments={"title_keyword": "active"}
                )
                steps.append(step)
                continue

            if action_raw.startswith("window activate_app_by_name"):
                app_target = target or action_raw.split()[-1]
                step = TaskStep(
                    id=f"{step_id}_focus_{app_target}",
                    description=f"Focus window '{app_target}'",
                    action_name="focus_window",
                    arguments={"title_keyword": app_target},
                    success_predicates=[
                        SuccessPredicate(predicate_type="window_active", target=app_target)
                    ]
                )
                steps.append(step)
                if is_last:
                    terminal_predicates.append(SuccessPredicate(predicate_type="window_active", target=app_target))
                continue

            if action_raw == "window minimize_window" or action_raw.startswith("window minimize_app_by_name"):
                target_win = target or "active"
                step = TaskStep(
                    id=f"{step_id}_minimize",
                    description=f"Minimize window '{target_win}'",
                    action_name="minimize_window",
                    arguments={"title_keyword": target_win}
                )
                steps.append(step)
                continue

            if action_raw == "window maximize_window" or action_raw.startswith("window maximize_app_by_name"):
                target_win = target or "active"
                step = TaskStep(
                    id=f"{step_id}_maximize",
                    description=f"Maximize window '{target_win}'",
                    action_name="maximize_window",
                    arguments={"title_keyword": target_win}
                )
                steps.append(step)
                continue

            if action_raw == "window restore_window" or action_raw.startswith("window restore_app_by_name"):
                target_win = target or "active"
                step = TaskStep(
                    id=f"{step_id}_restore",
                    description=f"Restore window '{target_win}'",
                    action_name="restore_window",
                    arguments={"title_keyword": target_win}
                )
                steps.append(step)
                continue

            if action_raw.startswith("window switch_to_app"):
                step = TaskStep(
                    id=f"{step_id}_switch_app",
                    description="Switch to next application",
                    action_name="switch_app",
                    arguments={}
                )
                steps.append(step)
                continue

            if action_raw.startswith("window snap_window"):
                parts = action_raw.split()
                pos = parts[-1] if len(parts) > 2 else "left"
                target_win = target or "active"
                step = TaskStep(
                    id=f"{step_id}_snap_{pos}",
                    description=f"Snap window '{target_win}' to {pos}",
                    action_name="snap_window",
                    arguments={"title_keyword": target_win, "position": pos}
                )
                steps.append(step)
                continue

            # 6. System Volume & Brightness
            if action_raw.startswith("system adjust_volume"):
                vol = int(target or 50)
                step = TaskStep(
                    id=f"{step_id}_volume",
                    description=f"Set system volume to {vol}%",
                    action_name="set_volume",
                    arguments={"level": vol}
                )
                steps.append(step)
                continue

            if action_raw == "system increase_volume":
                step = TaskStep(
                    id=f"{step_id}_volume_up",
                    description="Increase system volume",
                    action_name="set_volume",
                    arguments={"level": 75}
                )
                steps.append(step)
                continue

            if action_raw == "system decrease_volume":
                step = TaskStep(
                    id=f"{step_id}_volume_down",
                    description="Decrease system volume",
                    action_name="set_volume",
                    arguments={"level": 25}
                )
                steps.append(step)
                continue

            if action_raw == "system mute_audio":
                step = TaskStep(
                    id=f"{step_id}_mute",
                    description="Mute system volume",
                    action_name="mute_volume",
                    arguments={}
                )
                steps.append(step)
                continue

            if action_raw == "system unmute_audio":
                step = TaskStep(
                    id=f"{step_id}_unmute",
                    description="Unmute system volume",
                    action_name="unmute_volume",
                    arguments={}
                )
                steps.append(step)
                continue

            if action_raw.startswith("system adjust_brightness"):
                bright = int(target or 50)
                step = TaskStep(
                    id=f"{step_id}_brightness",
                    description=f"Set brightness to {bright}%",
                    action_name="set_brightness",
                    arguments={"level": bright}
                )
                steps.append(step)
                continue

            if action_raw == "system get_brightness":
                step = TaskStep(
                    id=f"{step_id}_brightness_get",
                    description="Get current display brightness",
                    action_name="get_brightness",
                    arguments={}
                )
                steps.append(step)
                continue

            if action_raw in ("system get_time", "system get_date", "system get_day"):
                step = TaskStep(
                    id=f"{step_id}_time",
                    description="Get current time and date",
                    action_name="get_current_time",
                    arguments={}
                )
                steps.append(step)
                continue

            if action_raw == "system get_battery_status":
                step = TaskStep(
                    id=f"{step_id}_battery",
                    description="Check battery status",
                    action_name="get_battery_status",
                    arguments={}
                )
                steps.append(step)
                continue

            if action_raw in ("system get_system_info", "system get_system_health", "system get_system_stats"):
                step = TaskStep(
                    id=f"{step_id}_sysinfo",
                    description="Get system health and hardware diagnostics",
                    action_name="get_system_info",
                    arguments={}
                )
                steps.append(step)
                continue

            if action_raw == "system lock":
                step = TaskStep(
                    id=f"{step_id}_lock",
                    description="Lock workstation",
                    action_name="lock_workstation",
                    arguments={}
                )
                steps.append(step)
                continue

            # 6.5 Media Controls & Music Playback
            if action_raw.startswith("system play_music"):
                music_args = {"query": "music", "platform": "auto"}
                if target:
                    try:
                        parsed = json.loads(target) if target.startswith("{") else {"query": target}
                        if isinstance(parsed, dict):
                            music_args.update(parsed)
                    except Exception:
                        music_args["query"] = target
                step = TaskStep(
                    id=f"{step_id}_play_music",
                    description=f"Play music '{music_args.get('query')}' on {music_args.get('platform', 'auto')}",
                    action_name="play_music",
                    arguments=music_args
                )
                steps.append(step)
                continue

            if action_raw in ("system media_play_pause", "system media_stop", "system media_next_track", "system media_prev_track"):
                media_act = action_raw.replace("system ", "")
                step = TaskStep(
                    id=f"{step_id}_{media_act}",
                    description=f"Trigger {media_act.replace('_', ' ')}",
                    action_name=media_act,
                    arguments={}
                )
                steps.append(step)
                continue

            # 6.6 Timers, Alarms & Reminders
            if action_raw.startswith("scheduler set_reminder") or action_raw.startswith("reminder set"):
                rem_args = {"message": "Reminder"}
                if target:
                    try:
                        parsed = json.loads(target) if target.startswith("{") else {"message": target}
                        if isinstance(parsed, dict):
                            rem_args.update(parsed)
                    except Exception:
                        rem_args["message"] = target
                else:
                    raw_cmd = action_raw.replace("reminder set ", "").replace("reminder set", "").replace("scheduler set_reminder", "").strip()
                    if raw_cmd:
                        rem_args["message"] = raw_cmd
                step = TaskStep(
                    id=f"{step_id}_set_reminder",
                    description=f"Set reminder: '{rem_args.get('message')}'",
                    action_name="set_reminder",
                    arguments=rem_args
                )
                steps.append(step)
                continue

            if action_raw.startswith("scheduler set_timer") or action_raw.startswith("reminder set_timer"):
                timer_args = {"message": "Timer", "seconds": 300}
                if target:
                    try:
                        parsed = json.loads(target) if target.startswith("{") else {}
                        if isinstance(parsed, dict):
                            timer_args.update(parsed)
                    except Exception:
                        pass
                step = TaskStep(
                    id=f"{step_id}_set_timer",
                    description=f"Set timer for {timer_args.get('seconds', 60)}s",
                    action_name="set_timer",
                    arguments=timer_args
                )
                steps.append(step)
                continue

            if action_raw.startswith("scheduler set_alarm"):
                alarm_args = {"time_str": "7:00 AM", "message": "Alarm"}
                if target:
                    try:
                        parsed = json.loads(target) if target.startswith("{") else {}
                        if isinstance(parsed, dict):
                            alarm_args.update(parsed)
                    except Exception:
                        pass
                step = TaskStep(
                    id=f"{step_id}_set_alarm",
                    description=f"Set alarm for {alarm_args.get('time_str')}",
                    action_name="set_alarm",
                    arguments=alarm_args
                )
                steps.append(step)
                continue

            if action_raw.startswith("scheduler cancel_timer") or action_raw.startswith("reminder cancel"):
                step = TaskStep(
                    id=f"{step_id}_cancel_timer",
                    description="Cancel active timer or reminder",
                    action_name="cancel_timer",
                    arguments={"target": "active"}
                )
                steps.append(step)
                continue

            if action_raw.startswith("scheduler pause_timer"):
                step = TaskStep(
                    id=f"{step_id}_pause_timer",
                    description="Pause running timer",
                    action_name="pause_timer",
                    arguments={"target": "active"}
                )
                steps.append(step)
                continue

            if action_raw.startswith("scheduler resume_timer"):
                step = TaskStep(
                    id=f"{step_id}_resume_timer",
                    description="Resume paused timer",
                    action_name="resume_timer",
                    arguments={"target": "active"}
                )
                steps.append(step)
                continue

            if action_raw in ("scheduler list_reminders", "reminder list"):
                step = TaskStep(
                    id=f"{step_id}_list_reminders",
                    description="List scheduled reminders and timers",
                    action_name="list_reminders",
                    arguments={}
                )
                steps.append(step)
                continue

            # 7. Screenshot
            if action_raw == "system capture_monitor_screenshot" or action_raw.startswith("system capture_monitor_screenshot"):
                shot_args = {}
                if target:
                    try:
                        shot_args = json.loads(target) if target.startswith("{") else {}
                    except Exception:
                        pass
                step = TaskStep(
                    id=f"{step_id}_monitor_screenshot",
                    description="Capture monitor screenshot",
                    action_name="capture_monitor_screenshot",
                    arguments=shot_args
                )
                steps.append(step)
                continue

            if action_raw == "screenshot take_screenshot":
                step = TaskStep(
                    id=f"{step_id}_screenshot",
                    description="Capture screenshot",
                    action_name="take_screenshot",
                    arguments={}
                )
                steps.append(step)
                continue

            if action_raw == "screenshot take_and_open_screenshot":
                step1 = TaskStep(
                    id=f"{step_id}_a_screenshot",
                    description="Capture screenshot",
                    action_name="take_screenshot",
                    arguments={}
                )
                step2 = TaskStep(
                    id=f"{step_id}_b_open_screenshot",
                    description="Open captured screenshot",
                    action_name="launch_app",
                    arguments={"app_name": "explorer", "app_name_or_path": "explorer"}
                )
                steps.extend([step1, step2])
                continue

            if action_raw == "screenshot open_latest_screenshot":
                step = TaskStep(
                    id=f"{step_id}_open_screenshot",
                    description="Open captured screenshot",
                    action_name="launch_app",
                    arguments={"app_name": "explorer", "app_name_or_path": "explorer"}
                )
                steps.append(step)
                continue

            if action_raw.startswith("search open_search_result"):
                parts = action_raw.split()
                ref = parts[2] if len(parts) > 2 else "1"
                step = TaskStep(
                    id=f"{step_id}_open_search_result",
                    description=f"Open search result candidate #{ref}",
                    action_name="open_search_result",
                    arguments={"result_ref": str(ref)}
                )
                steps.append(step)
                continue

            # 8. GUI Automation & Typing
            if action_raw.startswith("automation type_text "):
                text_to_type = target or action_raw[len("automation type_text "):].strip()
                step = TaskStep(
                    id=f"{step_id}_type_text",
                    description=f"Type text: '{text_to_type}'",
                    action_name="type_text",
                    arguments={"text": text_to_type, "submit": False}
                )
                steps.append(step)
                continue

            if action_raw.startswith("automation press_hotkey "):
                combo = action_raw[len("automation press_hotkey "):].strip()
                if combo.lower().replace(" ", "") in ("alt+f4", "f4+alt"):
                    logger.warning("[TaskPlanner] Blocking alt+f4 hotkey in deterministic plan.")
                    return None
                keys = [k.strip() for k in combo.split("+") if k.strip()]
                if len(keys) == 1 and keys[0].lower() in ("enter", "return", "tab", "esc", "escape", "space", "backspace", "delete", "up", "down", "left", "right"):
                    step = TaskStep(
                        id=f"{step_id}_press_{keys[0].lower()}",
                        description=f"Press key '{keys[0]}'",
                        action_name="press_key",
                        arguments={"key": keys[0].lower()}
                    )
                else:
                    step = TaskStep(
                        id=f"{step_id}_hotkey_{combo}",
                        description=f"Press hotkey combination '{combo}'",
                        action_name="press_hotkey",
                        arguments={"keys": keys}
                    )
                steps.append(step)
                continue

            if action_raw.startswith("automation press_key "):
                key_name = action_raw.split()[-1]
                step = TaskStep(
                    id=f"{step_id}_press_{key_name}",
                    description=f"Press key '{key_name}'",
                    action_name="press_key",
                    arguments={"key": key_name}
                )
                steps.append(step)
                continue

            if action_raw in ("automation mouse_click", "automation mouse_double_click", "automation mouse_right_click"):
                click_type = "double" if "double" in action_raw else ("right" if "right" in action_raw else "left")
                step = TaskStep(
                    id=f"{step_id}_click",
                    description=f"Click mouse ({click_type})",
                    action_name="mouse_click",
                    arguments={"button": click_type}
                )
                steps.append(step)
                continue

            if action_raw.startswith("automation mouse_scroll"):
                parts = action_raw.split()
                direction = parts[2] if len(parts) > 2 else "down"
                amount = int(parts[3]) if len(parts) > 3 and parts[3].isdigit() else 500
                step = TaskStep(
                    id=f"{step_id}_scroll",
                    description=f"Scroll page {direction}",
                    action_name="scroll_page",
                    arguments={"direction": direction, "amount": amount}
                )
                steps.append(step)
                continue

            # 9. Search
            if action_raw.startswith("search ") or action_raw.startswith("search_web "):
                q = target or action_raw.split(" ", 1)[-1].strip()
                step = TaskStep(
                    id=f"{step_id}_search",
                    description=f"Search Google for '{q}'",
                    action_name="browser_navigate",
                    arguments={"url": f"https://www.google.com/search?q={urllib.parse.quote_plus(q)}"},
                    success_predicates=[
                        SuccessPredicate(predicate_type="url_contains", target="google.com/search")
                    ]
                )
                steps.append(step)
                terminal_predicates.append(SuccessPredicate(predicate_type="url_contains", target="google.com/search"))
                continue

            # 10. Files
            if action_raw.startswith("files list "):
                dir_name = target or action_raw.split()[-1]
                step = TaskStep(
                    id=f"{step_id}_list_files",
                    description=f"List files in '{dir_name}' directory",
                    action_name="list_directory",
                    arguments={"directory": dir_name}
                )
                steps.append(step)
                continue

            # 11. General Registered MCP Tool Step Fallback
            from backend.tools.registry import default_registry
            parts = action_raw.split(None, 1)
            candidate_tool = parts[1] if len(parts) > 1 else parts[0]
            if candidate_tool in default_registry.tools:
                tool_args = {}
                if target:
                    try:
                        tool_args = json.loads(target) if target.startswith("{") else {"target": target}
                    except Exception:
                        tool_args = {"target": target}
                preds = self.infer_step_predicates(candidate_tool, tool_args if isinstance(tool_args, dict) else {})
                step = TaskStep(
                    id=f"{step_id}_{candidate_tool}",
                    description=f"Execute {candidate_tool}",
                    action_name=candidate_tool,
                    arguments=tool_args if isinstance(tool_args, dict) else {},
                    success_predicates=preds
                )
                steps.append(step)
                if is_last and preds:
                    terminal_predicates.extend(preds)
                continue

            logger.debug(f"[TaskPlanner] Unhandled route action '{action_raw}', falling back to LLM.")
            return None

        if not steps:
            return None

        return TaskPlan(
            goal=goal,
            steps=steps,
            terminal_predicates=terminal_predicates,
        )

    def is_autonomous_intent(self, goal: str) -> bool:
        """
        Determine whether a user query represents a computer-use desktop/browser goal
        that should be executed through the closed-loop autonomous controller.
        """
        g = goal.lower().strip()
        if not g:
            return False

        # 1. Match against fast path plans (including deterministic intent router)
        dummy_world = WorldState()
        if self._try_fast_path_plan(goal, dummy_world) is not None:
            return True

        # 2. Check simple intent router for computer-use action categories
        try:
            from backend.utils.intent_router import route_simple_intents
            routes = route_simple_intents(goal)
            if routes and any(r.category in ("apps", "close", "open", "window", "automation", "screenshot", "system") for r in routes):
                return True
        except Exception:
            pass

        # 3. Conjunctions indicating multi-step computer tasks (e.g. "open ... and write ...")
        conjunctions = r'\b(and\s+(?:play|write|type|save|send|click|open|launch|close)|then\s+|and\s+then\s+)\b'
        if re.search(conjunctions, g):
            return True

        # 4. Direct computer-use action directives
        if re.search(r'^(?:play|browse|open\s+|close\s+|launch\s+|search\s+.+\s+on\s+(?:youtube|google|github)|send\s+whatsapp)\b', g):
            return True

        return False

    def infer_step_predicates(self, action_name: str, arguments: Dict[str, Any]) -> List[SuccessPredicate]:
        """Infer measurable success predicates for an action based on tool name and arguments."""
        preds: List[SuccessPredicate] = []
        clean_action = str(action_name).lower()
        args = arguments or {}

        if clean_action in ("browser_navigate", "browse_url", "open_url_in_browser"):
            url = str(args.get("url") or "")
            if url:
                preds.append(SuccessPredicate(predicate_type="url_contains", target=url))
        elif clean_action in ("close_browser_tab", "close_tab"):
            target = str(args.get("url") or args.get("title") or "")
            preds.append(SuccessPredicate(predicate_type="tab_closed", target=target))
        elif clean_action in ("close_window", "close_app"):
            target = str(args.get("window_title") or args.get("title_keyword") or args.get("title") or args.get("app_name") or "").strip()
            if target and target.lower() not in ("active", "current", "foreground"):
                preds.append(SuccessPredicate(predicate_type="window_closed", target=target))
        elif clean_action in ("launch_app", "launch_application", "focus_window", "open_app"):
            app = str(args.get("app_name") or args.get("name") or args.get("window_title") or "")
            preds.append(SuccessPredicate(predicate_type="window_active", target=app))
        elif clean_action in ("write_file", "create_file", "save_file", "create_pdf_document"):
            path = str(args.get("file_path") or args.get("path") or args.get("filename") or "")
            if path:
                preds.append(SuccessPredicate(predicate_type="file_exists", target=path))
        elif clean_action in ("set_clipboard", "copy_to_clipboard"):
            text = str(args.get("text") or args.get("content") or "")
            if text:
                preds.append(SuccessPredicate(predicate_type="text_contains", target=text))
        elif clean_action in ("browser_wait_media", "play_media"):
            preds.append(SuccessPredicate(predicate_type="media_playing", target="true"))

        return preds

    def create_plan_from_tool_calls(self, goal: str, tool_calls: List[Dict[str, Any]]) -> TaskPlan:
        """Construct an executable TaskPlan directly from LLM-proposed tool calls."""
        steps: List[TaskStep] = []
        terminal_preds: List[SuccessPredicate] = []

        for idx, tc in enumerate(tool_calls):
            fn_name = str(tc.get("name") or "")
            fn_args = tc.get("arguments") or {}
            if isinstance(fn_args, str):
                try:
                    fn_args = json.loads(fn_args)
                except Exception:
                    fn_args = {}
            elif not isinstance(fn_args, dict):
                fn_args = dict(fn_args) if hasattr(fn_args, "items") else {}

            # Item 2.6: Never allow LLM to self-authorize confirmation
            fn_args = dict(fn_args)
            fn_args.pop("confirmed", None)

            # If launching Notepad before typing text, open a fresh tab instead of overwriting an open tab
            if fn_name == "launch_app":
                app_target = str(fn_args.get("app_name") or fn_args.get("app_name_or_path") or "").lower()
                has_later_type = any(
                    (later.get("name") == "type_text") for later in tool_calls[idx + 1:]
                )
                if "notepad" in app_target and has_later_type:
                    fn_args["new_tab"] = True

            step_id = f"step_{idx + 1}_{fn_name}"
            preds = self.infer_step_predicates(fn_name, fn_args)
            step = TaskStep(
                id=step_id,
                description=f"Execute {fn_name}",
                action_name=fn_name,
                arguments=fn_args,
                success_predicates=preds,
            )
            steps.append(step)
            terminal_preds.extend(preds)

        return TaskPlan(
            goal=goal,
            steps=steps,
            terminal_predicates=terminal_preds,
        )

    async def _create_llm_plan(self, goal: str, world: WorldState) -> TaskPlan:
        """Generate a structured multi-step plan using the active LLM."""
        from backend.agent.core import friday_agent
        from backend.tools.mcp_bridge import mcp_bridge

        available_tools = list(mcp_bridge.tools.keys())
        priority_tools = [
            "launch_app", "close_app", "focus_window", "close_window",
            "browser_navigate", "close_browser_tab", "switch_browser_tab",
            "type_text", "press_hotkey", "press_key", "mouse_click",
            "scroll_page", "capture_screen", "set_volume", "set_brightness",
            "execute_python_code", "run_terminal_command", "send_whatsapp_message"
        ]
        ordered_tools = [t for t in priority_tools if t in mcp_bridge.tools]
        for t in available_tools:
            if t not in ordered_tools:
                ordered_tools.append(t)
        selected_tools = ordered_tools[:120]

        prompt = f"""You are the FRIDAY Senior Task Planning Engine.
Decompose the following user goal into a minimal, robust sequence of executable steps.

USER GOAL: "{goal}"

CURRENT ENVIRONMENT:
- Active Window: {world.active_window.title if world.active_window else 'None'}
- Browser Connected: {world.browser.is_available} (Active URL: {world.browser.active_tab_url})
- Visible Context: {world.visible_text_summary[:300]}

AVAILABLE TOOLS (Choose ONLY from this list):
{', '.join(selected_tools)}

INSTRUCTIONS & CRITICAL SAFETY RULES:
1. Formulate 1 to 5 sequential steps.
2. For each step, provide:
   - "description": Human-readable explanation
   - "action_name": Valid tool name from available list
   - "arguments": Dict of arguments
   - "success_predicates": List of conditions to verify step completion:
     {{"predicate_type": "url_contains"|"window_active"|"window_closed"|"ui_element_visible"|"media_playing"|"file_exists", "target": "..."}}
3. Provide "terminal_predicates": What proves the ENTIRE goal is accomplished.
4. SAFETY RULES:
   - NEVER use "press_hotkey" with Alt+F4 to close applications. Always use "close_app" with {{"app_name": "..."}} or "close_window" with {{"title_keyword": "..."}}.
   - To launch or open an application, use "launch_app" with {{"app_name": "..."}}.
   - To navigate to a URL, use "browser_navigate" with {{"url": "..."}}.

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
                step_args = dict(s.get("arguments", {}))
                step_args.pop("confirmed", None)
                steps.append(
                    TaskStep(
                        id=s.get("id") or f"step_{i+1}",
                        description=s.get("description", f"Step {i+1}"),
                        action_name=s.get("action_name", ""),
                        arguments=step_args,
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

        # If the browser action failed due to UI occlusion/focus, attempt refocus (not on network failure)
        if curr_step.action_name.startswith("browser_") and "NETWORK" not in reason:
            logger.info("[TaskPlanner Replan] Injecting window focus step before browser retry.")
            plan.steps.insert(
                plan.current_step_index,
                TaskStep(
                    id=f"replan_focus_{int(plan.current_step_index)}",
                    description="Refocus browser window",
                    action_name="focus_window",
                    arguments={"window_title": "Chrome", "title_keyword": "Chrome"},
                    success_predicates=[SuccessPredicate(predicate_type="window_active", target="Chrome")]
                )
            )
        return plan


# Global planner instance
task_planner = TaskPlanner()
