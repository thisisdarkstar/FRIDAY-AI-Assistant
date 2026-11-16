"""
Memory session & context tests (Step 9).

Verifies:
1. Conversation history is isolated by session_id (no cross-session contamination).
2. get_relevant_context returns session-scoped recency + query-relevant turns.
3. compact_old_history bounds growth by keeping only the most recent N turns.
4. prune_expired_history removes turns older than the age cutoff.
5. Backward compatibility: default-session logging + legacy get_recent_history still work.
"""

import os
import tempfile
import time as _time
from datetime import datetime, timezone, timedelta

from backend.memory.store import MemoryStore


def _fresh_store():
    path = os.path.join(tempfile.mkdtemp(prefix="friday_mem9_"), "mem.db")
    return MemoryStore(db_path=path)


def test_session_isolation():
    store = _fresh_store()
    store.log_interaction("user", "book a flight to Paris", session_id="s1")
    store.log_interaction("assistant", "Booked.", session_id="s1")
    store.log_interaction("user", "what is the capital of Japan", session_id="s2")

    s1 = store.get_recent_history(limit=10, session_id="s1")
    s2 = store.get_recent_history(limit=10, session_id="s2")

    assert len(s1) == 2
    assert len(s2) == 1
    assert all("Paris" in t["content"] or t["role"] == "assistant" for t in s1)
    assert "Japan" in s2[0]["content"]
    # No bleed: s2 must not contain the Paris turn.
    assert not any("Paris" in t["content"] for t in s2)


def test_relevant_context_prefers_session_and_query():
    store = _fresh_store()
    # Session s1 has a mix of topics.
    store.log_interaction("user", "my favorite programming language is Python", session_id="s1")
    store.log_interaction("assistant", "Noted, Python it is.", session_id="s1")
    for i in range(10):
        store.log_interaction("user", f"unrelated chatter number {i}", session_id="s1")
    # Different session should never surface here.
    store.log_interaction("user", "Python secret in another session", session_id="s2")

    ctx = store.get_relevant_context("tell me about Python", session_id="s1", recent_limit=3, relevant_limit=3)
    contents = " ".join(t["content"] for t in ctx)
    # The pertinent older Python turn is recalled via relevance.
    assert "favorite programming language is Python" in contents
    # No cross-session bleed.
    assert "another session" not in contents


def test_compaction_bounds_growth():
    store = _fresh_store()
    for i in range(60):
        store.log_interaction("user", f"turn {i}", session_id="s1")
    deleted = store.compact_old_history(session_id="s1", keep_recent=40)
    assert deleted == 20
    remaining = store.get_recent_history(limit=1000, session_id="s1")
    assert len(remaining) == 40
    # The most recent turns are retained.
    assert remaining[-1]["content"] == "turn 59"


def test_pruning_removes_old_turns():
    store = _fresh_store()
    # Insert one recent turn.
    store.log_interaction("user", "recent turn", session_id="s1")
    # Manually insert an old turn (100 hours ago) directly.
    old_iso = (datetime.now(timezone.utc) - timedelta(hours=100)).isoformat()
    with store._get_connection() as conn:
        conn.cursor().execute(
            "INSERT INTO conversation_history (role, content, intent, timestamp, session_id) VALUES (?,?,?,?,?)",
            ("user", "ancient turn", None, old_iso, "s1"),
        )
        conn.commit()

    deleted = store.prune_expired_history(max_age_hours=72.0)
    assert deleted == 1
    remaining = store.get_recent_history(limit=10, session_id="s1")
    assert len(remaining) == 1
    assert remaining[0]["content"] == "recent turn"


def test_backward_compatible_default_session():
    store = _fresh_store()
    # Legacy call signatures (no session_id) must still work and land in 'default'.
    store.log_interaction("user", "hello")
    store.log_interaction("assistant", "hi there")
    hist = store.get_recent_history(limit=10)  # unscoped
    assert len(hist) == 2
    scoped = store.get_recent_history(limit=10, session_id="default")
    assert len(scoped) == 2
