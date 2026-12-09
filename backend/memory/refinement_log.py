"""
FRIDAY v10 Refinement Dataset Recorder
Logs DesktopIntent misroutes, task failures, unknown tools, and fast-path rescues
to `data/v10_refinement_log.jsonl` for future fine-tuning (v11+).
"""

import json
import logging
import os
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

REFINEMENT_LOG_PATH = Path(__file__).resolve().parents[2] / "data" / "v10_refinement_log.jsonl"
_lock = threading.Lock()


def record_refinement_case(
    query: str,
    event_type: str,
    predicted_tool: Optional[str] = None,
    expected_tool: Optional[str] = None,
    model_name: str = "friday:latest",
    details: str = "",
) -> None:
    """Append a structured routing-failure or fast-path-rescue record to JSONL."""
    clean_q = (query or "").strip()
    if not clean_q:
        return
    try:
        from backend.utils.pii_redactor import redact_sensitive_data
        clean_q, _ = redact_sensitive_data(clean_q)
        clean_details, _ = redact_sensitive_data(str(details or "")[:300])
    except Exception:
        clean_details = str(details or "")[:300]

    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "query": clean_q,
        "event_type": event_type,
        "predicted_tool": predicted_tool,
        "expected_tool": expected_tool,
        "model": model_name,
        "details": clean_details,
    }
    try:
        with _lock:
            REFINEMENT_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
            with open(REFINEMENT_LOG_PATH, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except Exception as e:
        logger.debug(f"[RefinementLog] Could not write entry: {e}")


def read_refinement_cases(limit: int = 50) -> Dict[str, Any]:
    """Return summary counts by event_type and the most recent refinement entries."""
    if not REFINEMENT_LOG_PATH.is_file():
        return {"total": 0, "by_type": {}, "entries": [], "path": str(REFINEMENT_LOG_PATH)}

    entries: List[Dict[str, Any]] = []
    by_type: Dict[str, int] = {}
    with _lock:
        try:
            with open(REFINEMENT_LOG_PATH, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        obj = json.loads(line)
                    except Exception:
                        continue
                    et = obj.get("event_type", "unknown")
                    by_type[et] = by_type.get(et, 0) + 1
                    entries.append(obj)
        except Exception as e:
            logger.debug(f"[RefinementLog] Read error: {e}")

    return {
        "total": len(entries),
        "by_type": by_type,
        "entries": entries[-max(1, int(limit)):],
        "path": str(REFINEMENT_LOG_PATH),
    }
