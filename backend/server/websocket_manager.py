"""
WebSocket Connection & Event Streaming Manager for FRIDAY
Handles real-time telemetry, transcription streams, and frontend event broadcasting.
"""

import asyncio
import json
import logging
from typing import Any, Dict, Set
from fastapi import WebSocket

logger = logging.getLogger(__name__)


class WebSocketManager:
    """Manages active client WebSocket connections and broadcasts events."""

    def __init__(self):
        self.active_connections: Set[WebSocket] = set()
        self._lock = asyncio.Lock()

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        async with self._lock:
            self.active_connections.add(websocket)
        logger.info(f"WebSocket connected. Total active: {len(self.active_connections)}")

    async def disconnect(self, websocket: WebSocket) -> None:
        async with self._lock:
            self.active_connections.discard(websocket)
        logger.info(f"WebSocket disconnected. Total active: {len(self.active_connections)}")

    async def broadcast(self, event_type: str, data: Dict[str, Any]) -> None:
        """Broadcast a structured versioned JSON event to all connected clients."""
        payload = {
            "v": 1,
            "type": event_type,
            "data": data,
        }
        message = json.dumps(payload)
        async with self._lock:
            disconnected = set()
            for connection in self.active_connections:
                try:
                    await connection.send_text(message)
                except Exception:
                    disconnected.add(connection)
            for dead in disconnected:
                self.active_connections.discard(dead)

    async def send_to(self, websocket: WebSocket, event_type: str, data: Dict[str, Any]) -> None:
        """Send a versioned event to a specific client."""
        payload = {"v": 1, "type": event_type, "data": data}
        try:
            await websocket.send_text(json.dumps(payload))
        except Exception as e:
            logger.warning(f"Error sending message to websocket: {e}")


# Global instance
ws_manager = WebSocketManager()


def broadcast_sync(event_type: str, data: Dict[str, Any]) -> None:
    """Safely broadcast a WebSocket event from synchronous functions or worker threads."""
    try:
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            loop = None

        if loop and loop.is_running():
            asyncio.create_task(ws_manager.broadcast(event_type, data))
        else:
            asyncio.run(ws_manager.broadcast(event_type, data))
    except Exception as e:
        logger.debug(f"broadcast_sync error: {e}")

