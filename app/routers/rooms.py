from __future__ import annotations

from dataclasses import dataclass

from fastapi import APIRouter, Query, WebSocket, WebSocketDisconnect

from app.schemas import RoomUsers

router = APIRouter(tags=["rooms"])


@dataclass
class RoomConnection:
    username: str
    websocket: WebSocket


class RoomManager:
    def __init__(self) -> None:
        self.rooms: dict[str, list[RoomConnection]] = {}

    async def connect(self, room_id: str, username: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self.rooms.setdefault(room_id, []).append(RoomConnection(username, websocket))
        await self.broadcast(room_id, {"type": "join", "room_id": room_id, "username": username})

    def disconnect(self, room_id: str, username: str, websocket: WebSocket) -> None:
        connections = self.rooms.get(room_id, [])
        self.rooms[room_id] = [
            connection
            for connection in connections
            if connection.websocket is not websocket or connection.username != username
        ]
        if not self.rooms[room_id]:
            del self.rooms[room_id]

    async def broadcast(self, room_id: str, payload: dict) -> None:
        for connection in list(self.rooms.get(room_id, [])):
            await connection.websocket.send_json(payload)

    def get_users(self, room_id: str) -> list[str]:
        return [connection.username for connection in self.rooms.get(room_id, [])]

    def reset(self) -> None:
        self.rooms.clear()


room_manager = RoomManager()


@router.websocket("/ws/rooms/{room_id}")
async def room_websocket(
    websocket: WebSocket,
    room_id: str,
    username: str = Query(default=""),
) -> None:
    if not username.strip():
        await websocket.close(code=1008)
        return

    await room_manager.connect(room_id, username, websocket)
    try:
        while True:
            payload = await websocket.receive_json()
            text = str(payload.get("text", ""))
            if len(text) > 300:
                await websocket.send_json({"type": "error", "detail": "Message is too long"})
                continue
            if payload.get("type") == "message":
                await room_manager.broadcast(
                    room_id,
                    {
                        "type": "message",
                        "room_id": room_id,
                        "username": username,
                        "text": text,
                    },
                )
    except WebSocketDisconnect:
        room_manager.disconnect(room_id, username, websocket)


@router.get("/rooms/{room_id}/users", response_model=RoomUsers)
def get_room_users(room_id: str) -> dict:
    return {"room_id": room_id, "users": room_manager.get_users(room_id)}
