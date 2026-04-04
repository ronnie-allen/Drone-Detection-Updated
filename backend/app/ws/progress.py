from fastapi import WebSocket, WebSocketDisconnect
import logging
import asyncio
import json

logger = logging.getLogger(__name__)


class ConnectionManager:
    def __init__(self):
        self.active_connections: dict[str, WebSocket] = {}
        self._queues: dict[str, asyncio.Queue] = {}

    async def connect(self, job_id: str, ws: WebSocket):
        await ws.accept()
        self.active_connections[job_id] = ws
        self._queues[job_id] = asyncio.Queue()
        logger.info(f"WebSocket connected for job {job_id}")

    def disconnect(self, job_id: str):
        self.active_connections.pop(job_id, None)
        self._queues.pop(job_id, None)
        logger.info(f"WebSocket disconnected for job {job_id}")

    async def send_progress(self, job_id: str, data: dict):
        ws = self.active_connections.get(job_id)
        if ws:
            try:
                await ws.send_json(data)
            except Exception as e:
                logger.error(f"Failed to send progress for job {job_id}: {e}")
                self.disconnect(job_id)

    def has_connection(self, job_id: str) -> bool:
        return job_id in self.active_connections


manager = ConnectionManager()
