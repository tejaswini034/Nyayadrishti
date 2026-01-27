# backend/app/api/websocket.py

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from typing import Dict, List
from datetime import datetime, timezone
import json

from app.api.auth import get_current_user_optional
from app.utils.cache_manager import cache_manager

router = APIRouter()


class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, List[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, user_id: str, role: str):
        await websocket.accept()
        self.active_connections.setdefault(user_id, []).append(websocket)

        await self.send_personal(
            user_id,
            {
                "type": "system.connected",
                "role": role,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            },
        )

    def disconnect(self, websocket: WebSocket, user_id: str):
        if user_id in self.active_connections:
            try:
                self.active_connections[user_id].remove(websocket)
                if not self.active_connections[user_id]:
                    del self.active_connections[user_id]
            except ValueError:
                pass

    async def send_personal(self, user_id: str, payload: dict):
        for ws in self.active_connections.get(user_id, []):
            try:
                await ws.send_json(payload)
            except Exception:
                pass

    async def broadcast(self, payload: dict):
        for conns in self.active_connections.values():
            for ws in conns:
                try:
                    await ws.send_json(payload)
                except Exception:
                    pass


manager = ConnectionManager()


@router.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    current_user: dict = Depends(get_current_user_optional),
):
    user_id = str(current_user["id"]) if current_user else "public"
    role = current_user["role"] if current_user else "public"

    await manager.connect(websocket, user_id, role)

    try:
        while True:
            raw = await websocket.receive_text()
            message = json.loads(raw)

            if message.get("type") == "ping":
                await websocket.send_json(
                    {
                        "type": "pong",
                        "timestamp": datetime.utcnow().isoformat(),
                    }
                )

    except WebSocketDisconnect:
        manager.disconnect(websocket, user_id)


# ------------------------------------------------------------------
# EVENT NOTIFIERS (CALLED FROM SERVICES / APIs)
# ------------------------------------------------------------------

async def notify_case_updated(cnr_number: str):
    cache_manager.clear_pattern("case_")
    cache_manager.clear_pattern("analytics_")

    await manager.broadcast(
        {
            "type": "case.updated",
            "cnr_number": cnr_number,
            "timestamp": datetime.utcnow().isoformat(),
        }
    )


async def notify_hearing_updated(cnr_number: str):
    cache_manager.clear_pattern("case_")
    cache_manager.clear_pattern("analytics_")

    await manager.broadcast(
        {
            "type": "hearing.updated",
            "cnr_number": cnr_number,
            "timestamp": datetime.utcnow().isoformat(),
        }
    )


async def notify_alert(user_id: str, payload: dict):
    await manager.send_personal(
        user_id,
        {
            "type": "alert",
            "payload": payload,
            "timestamp": datetime.utcnow().isoformat(),
        },
    )


# ------------------------------------------------------------------
# DEBUG / ADMIN
# ------------------------------------------------------------------

@router.get("/ws/connections")
async def get_active_connections():
    return {
        "total_connections": sum(len(v) for v in manager.active_connections.values()),
        "users": {
            uid: len(conns)
            for uid, conns in manager.active_connections.items()
        },
    }
