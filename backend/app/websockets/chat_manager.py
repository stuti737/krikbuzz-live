from collections import defaultdict
from fastapi import WebSocket


class ChatConnectionManager:

    def __init__(self):
        self.active_connections = defaultdict(list)

    async def connect(self, match_id: int, websocket: WebSocket):
        await websocket.accept()
        self.active_connections[match_id].append(websocket)

    def disconnect(self, match_id: int, websocket: WebSocket):
        if websocket in self.active_connections[match_id]:
            self.active_connections[match_id].remove(websocket)

    async def broadcast(self, match_id: int, message: dict):
        connections = self.active_connections[match_id]

        for connection in connections.copy():
            try:
                await connection.send_json(message)
            except Exception:
                self.disconnect(match_id, connection)


chat_manager = ChatConnectionManager()