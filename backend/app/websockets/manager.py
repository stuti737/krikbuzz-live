import asyncio
from fastapi import WebSocket


class ConnectionManager:

    def __init__(self):
        self.active_connections: dict[int, list[WebSocket]] = {}
        self.match_locks: dict[int, asyncio.Lock] = {}

    def get_match_lock(self, match_id: int):
        if match_id not in self.match_locks:
            self.match_locks[match_id] = asyncio.Lock()

        return self.match_locks[match_id]

    def register(self, match_id: int, websocket: WebSocket):
        if match_id not in self.active_connections:
            self.active_connections[match_id] = []

        self.active_connections[match_id].append(websocket)

    def disconnect(self, match_id: int, websocket: WebSocket):
        if match_id in self.active_connections:
            if websocket in self.active_connections[match_id]:
                self.active_connections[match_id].remove(websocket)

            if not self.active_connections[match_id]:
                del self.active_connections[match_id]

    async def broadcast(self, match_id: int, message: dict):
        async with self.get_match_lock(match_id):
            connections = self.active_connections.get(match_id, []).copy()

            for connection in connections:
                try:
                    await connection.send_json(message)
                except Exception:
                    self.disconnect(match_id, connection)


manager = ConnectionManager()