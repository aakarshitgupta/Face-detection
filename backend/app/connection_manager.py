from fastapi import WebSocket

from app.schemas import StreamFrame


class StreamConnectionManager:
    def __init__(self) -> None:
        self._connections: set[WebSocket] = set()

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        self._connections.add(websocket)

    def disconnect(self, websocket: WebSocket) -> None:
        self._connections.discard(websocket)

    async def broadcast(self, frame: StreamFrame) -> None:
        stale: list[WebSocket] = []
        payload = frame.model_dump_json()
        for websocket in self._connections:
            try:
                await websocket.send_text(payload)
            except RuntimeError:
                stale.append(websocket)
        for websocket in stale:
            self.disconnect(websocket)

