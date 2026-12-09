"""
Markdown-driven Skill Loader and Registry for FRIDAY.

Skills live as `.md` files in `backend/skills/` with lightweight YAML-style
frontmatter (`name`, `description`, `triggers`, `tools`, `escalate`) and
markdown workflow instructions in the body.
"""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

_SKILLS_DIR = Path(__file__).resolve().parent
_WORD_RE = re.compile(r"[a-z0-9_]+")
_STOP_WORDS = frozenset({
    "a", "an", "and", "or", "the", "to", "for", "of", "in", "on", "by", "with",
    "from", "open", "search", "find", "use", "get", "make", "create", "do", "is",
})


@dataclass(frozen=True)
class Skill:
    """A parsed Markdown skill definition."""

    name: str
    description: str
    triggers: Tuple[str, ...] = ()
    tools: Tuple[str, ...] = ()
    escalate: bool = True
    instructions: str = ""
    source_path: Optional[Path] = None


def _parse_bool(raw: str, default: bool = True) -> bool:
    val = raw.strip().lower()
    if val in {"true", "yes", "1", "on"}:
        return True
    if val in {"false", "no", "0", "off"}:
        return False
    return default


def _parse_inline_list(raw: str) -> List[str]:
    text = raw.strip()
    if text.startswith("[") and text.endswith("]"):
        text = text[1:-1]
    items: List[str] = []
    for part in text.split(","):
        cleaned = part.strip().strip("'\"")
        if cleaned:
            items.append(cleaned)
    return items


def _parse_frontmatter(raw_text: str) -> Tuple[Dict[str, object], str]:
    """Parse minimal `---` YAML-style frontmatter without external dependencies."""
    normalized = raw_text.replace("\r\n", "\n")
    if not normalized.startswith("---\n"):
        return {}, normalized.strip()

    end_idx = normalized.find("\n---", 4)
    if end_idx == -1:
        return {}, normalized.strip()

    header_block = normalized[4:end_idx]
    body = normalized[end_idx + 4 :].lstrip("\n").strip()

    meta: Dict[str, object] = {}
    current_list_key: Optional[str] = None

    for line in header_block.split("\n"):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue

        if stripped.startswith("- ") and current_list_key:
            item = stripped[2:].strip().strip("'\"")
            if item:
                existing = meta.setdefault(current_list_key, [])
                if isinstance(existing, list):
                    existing.append(item)
            continue

        current_list_key = None
        if ":" not in line:
            continue

        key, val = line.split(":", 1)
        key = key.strip().lower()
        val = val.strip()

        if not val:
            meta[key] = []
            current_list_key = key
        elif val.startswith("[") and val.endswith("]"):
            meta[key] = _parse_inline_list(val)
        elif key == "escalate":
            meta[key] = _parse_bool(val, default=True)
        else:
            meta[key] = val.strip("'\"")

    return meta, body


def parse_skill_file(path: Path) -> Optional[Skill]:
    """Load and parse a single `.md` skill file."""
    try:
        raw_text = path.read_text(encoding="utf-8")
    except Exception as exc:
        logger.warning(f"[SkillLoader] Failed reading {path}: {exc}")
        return None

    meta, body = _parse_frontmatter(raw_text)
    if not body:
        logger.warning(f"[SkillLoader] Skipping empty skill body: {path}")
        return None

    name = str(meta.get("name") or path.stem).strip()
    description = str(meta.get("description") or "").strip()

    raw_triggers = meta.get("triggers")
    triggers: Tuple[str, ...] = (
        tuple(str(t).strip().lower() for t in raw_triggers if str(t).strip())
        if isinstance(raw_triggers, list)
        else ()
    )

    raw_tools = meta.get("tools")
    tools: Tuple[str, ...] = (
        tuple(str(t).strip() for t in raw_tools if str(t).strip())
        if isinstance(raw_tools, list)
        else ()
    )

    escalate_val = meta.get("escalate", True)
    escalate = escalate_val if isinstance(escalate_val, bool) else _parse_bool(str(escalate_val), True)

    return Skill(
        name=name,
        description=description,
        triggers=triggers,
        tools=tools,
        escalate=escalate,
        instructions=body,
        source_path=path,
    )


class SkillRegistry:
    """Loads `.md` skills from disk and matches the most relevant skills per query."""

    def __init__(self, skills_dir: Optional[Path] = None) -> None:
        self.skills_dir = skills_dir or _SKILLS_DIR
        self._skills: List[Skill] = []
        self.reload()

    def reload(self) -> int:
        """Scan `skills_dir` for `.md` skill files and reload them."""
        loaded: List[Skill] = []
        if not self.skills_dir.exists():
            self._skills = []
            return 0

        for path in sorted(self.skills_dir.glob("*.md")):
            if path.name.lower() == "readme.md":
                continue
            skill = parse_skill_file(path)
            if skill is not None:
                loaded.append(skill)

        self._skills = loaded
        logger.info(f"[SkillRegistry] Loaded {len(loaded)} skills from {self.skills_dir}")
        return len(loaded)

    def list_skills(self) -> List[Skill]:
        return list(self._skills)

    def _score_skill(self, skill: Skill, q_lower: str, q_tokens: set[str]) -> int:
        score = 0
        for trigger in skill.triggers:
            if not trigger:
                continue
            if trigger in q_lower:
                # Phrase triggers get stronger weight than single-word overlap
                score += 6 if " " in trigger else 3

        if skill.description:
            desc_tokens = set(_WORD_RE.findall(skill.description.lower())) - _STOP_WORDS
            overlap = len((q_tokens - _STOP_WORDS) & desc_tokens)
            score += min(overlap, 3)

        return score

    def match(self, query: str, top_k: int = 2, min_score: int = 3) -> List[Skill]:
        """Return up to `top_k` skills relevant to `query`."""
        if not query or not self._skills:
            return []

        q_lower = query.lower().strip()
        q_tokens = set(_WORD_RE.findall(q_lower))
        scored: List[Tuple[int, Skill]] = []

        for skill in self._skills:
            score = self._score_skill(skill, q_lower, q_tokens)
            if score >= min_score:
                scored.append((score, skill))

        scored.sort(key=lambda pair: pair[0], reverse=True)
        return [skill for _, skill in scored[:top_k]]

    @staticmethod
    def format_prompt_block(skills: List[Skill]) -> str:
        """Render matched skills into a compact system-prompt block."""
        if not skills:
            return ""

        sections = [
            "=== ACTIVE WORKFLOW SKILLS ===",
            "Follow these matched workflow procedures and prefer their listed tools when applicable:",
        ]
        for skill in skills:
            tools_line = f"Preferred Tools: {', '.join(skill.tools)}\n" if skill.tools else ""
            sections.append(
                f"## Skill: {skill.name}\n"
                f"{tools_line}"
                f"{skill.instructions}"
            )
        return "\n\n".join(sections)


skill_registry = SkillRegistry()
