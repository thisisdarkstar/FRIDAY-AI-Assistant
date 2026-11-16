"""
FRIDAY AI - Autonomous Task & Command Queue Manager
Coordinates sequential execution of chained and background queued commands.
"""

import asyncio
import logging
import time
import uuid
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

logger = logging.getLogger("FRIDAY.TaskQueue")


@dataclass
class QueuedCommand:
    id: str
    command: str
    source: str = "voice"
    session_id: str = "voice"
    created_at: float = field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "command": self.command,
            "source": self.source,
            "session_id": self.session_id,
            "created_at": self.created_at,
        }


class TaskQueueManager:
    """
    Thread-safe FIFO Task Queue for FRIDAY.
    Allows users to chain commands ("open notepad and then open calculator")
    or queue tasks dynamically during active execution ("also open chrome").
    """

    def __init__(self):
        self._queue: List[QueuedCommand] = []
        self._lock = asyncio.Lock()
        self._is_processing: bool = False

    @property
    def is_processing(self) -> bool:
        return self._is_processing

    @is_processing.setter
    def is_processing(self, val: bool) -> None:
        self._is_processing = val

    def enqueue(self, command: str, source: str = "voice", session_id: str = "voice") -> QueuedCommand:
        """Add a command to the tail of the execution queue."""
        clean = (command or "").strip()
        if not clean:
            raise ValueError("Empty command cannot be queued.")

        cmd_id = f"cmd_{int(time.time() * 1000)}_{uuid.uuid4().hex[:6]}"
        item = QueuedCommand(id=cmd_id, command=clean, source=source, session_id=session_id)
        self._queue.append(item)
        logger.info(f"[TaskQueue] Enqueued command [{cmd_id}]: '{clean}' (Queue depth: {len(self._queue)})")
        self._broadcast_queue_state()
        return item

    def dequeue(self) -> Optional[QueuedCommand]:
        """Pop the next command from the head of the queue."""
        if not self._queue:
            return None
        item = self._queue.pop(0)
        logger.info(f"[TaskQueue] Dequeued command [{item.id}]: '{item.command}' (Remaining: {len(self._queue)})")
        self._broadcast_queue_state()
        return item

    def peek(self) -> Optional[QueuedCommand]:
        """Inspect the next command without removing it."""
        return self._queue[0] if self._queue else None

    def clear(self) -> int:
        """Purge all pending queued commands immediately (on hard stop or reset)."""
        count = len(self._queue)
        if count > 0:
            self._queue.clear()
            logger.info(f"[TaskQueue] Cleared {count} pending queued commands.")
            self._broadcast_queue_state()
        return count

    def size(self) -> int:
        return len(self._queue)

    def is_empty(self) -> bool:
        return len(self._queue) == 0

    def to_list(self) -> List[Dict[str, Any]]:
        return [item.to_dict() for item in self._queue]

    def _broadcast_queue_state(self) -> None:
        """Emit real-time queue depth and items over WebSocket."""
        try:
            from backend.server.websocket_manager import ws_manager
            payload = {
                "size": len(self._queue),
                "items": self.to_list(),
                "timestamp": time.time(),
            }
            asyncio.create_task(ws_manager.broadcast("task_queue_updated", payload))
        except Exception as e:
            logger.debug(f"[TaskQueue] Could not broadcast queue update: {e}")


# Global Singleton
task_queue_manager = TaskQueueManager()
