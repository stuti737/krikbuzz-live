
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from jose import jwt, JWTError
from sqlalchemy import select

from backend.app.core.config import settings
from backend.app.core.database import AsyncSessionLocal
from backend.app.models.user import User
from backend.app.models.match import Match
from backend.app.models.chat_message import ChatMessage
from backend.app.services.chat_moderation import moderate_message
from backend.app.services.chat_rate_limit import check_rate_limit
from backend.app.websockets.chat_manager import chat_manager


router = APIRouter(tags=["Realtime Fan Chat"])


@router.websocket("/ws/chat/{match_id}")
async def chat_websocket(websocket: WebSocket, match_id: int):

    await websocket.accept()

    try:
        # First message must contain the login token.
        auth_data = await websocket.receive_json()
        print("CHAT AUTH DATA RECEIVED", flush=True)
        token = auth_data.get("token")
        print("CHAT TOKEN RECEIVED:", bool(token), flush=True)
        last_message_id = auth_data.get("last_message_id", 0)

        if not isinstance(last_message_id, int) or last_message_id < 0:
            await websocket.close(code=1008)
            return

        try:
            payload = jwt.decode(
                token,
                settings.SECRET_KEY,
                algorithms=[settings.ALGORITHM]
            )
            user_id = int(payload["sub"])
            print("CHAT JWT VERIFIED:", user_id, flush=True)

        except (JWTError, ValueError, TypeError, KeyError) as error:
            print(
                "CHAT JWT VERIFICATION FAILED:",
                type(error).__name__,
                str(error),
                flush=True
            )
            await websocket.close(code=1008)
            return

        async with AsyncSessionLocal() as db:

            user = await db.get(User, user_id)
            match = await db.get(Match, match_id)

            if not user or not match:
                print("CHAT USER AND MATCH VERIFIED", flush=True)
                await websocket.close(code=1008)
                return

            # Register authenticated connection.
            print("CHAT CONNECTION REGISTERED", flush=True)
            chat_manager.active_connections[match_id].append(websocket)

            # Replay previously missed messages.
            result = await db.execute(
                select(ChatMessage)
                .where(
                    ChatMessage.match_id == match_id,
                    ChatMessage.id > last_message_id
                )
                .order_by(ChatMessage.id)
                .limit(100)
            )

            for item in result.scalars().all():
                await websocket.send_json({
                    "type": "chat_message",
                    "id": item.id,
                    "username": item.username,
                    "message": item.message,
                    "created_at": item.created_at.isoformat()
                })

            # Receive new messages continuously.
            print("CHAT READY TO RECEIVE MESSAGES", flush=True)
            while True:

                data = await websocket.receive_json()

                print("CHAT MESSAGE RECEIVED:", data, flush=True)

                message = data.get("message", "")

                if (
                    not isinstance(message, str)
                    or not message.strip()
                    or len(message) > 500
                ):
                    await websocket.send_json({
                        "type": "error",
                        "message": "Message must contain 1–500 characters."
                    })
                    continue

                if not check_rate_limit(user_id):
                    await websocket.send_json({
                        "type": "error",
                        "message": "Message limit reached. Try again shortly."
                    })
                    continue

                is_allowed = await moderate_message(message)

                print("MODERATION RESULT:", is_allowed, flush=True)

                if not is_allowed:
                    await websocket.send_json({
                        "type": "error",
                        "message": "Message blocked by moderation."
                    })
                    continue

                print("MESSAGE APPROVED. SAVING TO DATABASE...", flush=True)

                chat_message = ChatMessage(
                    match_id=match_id,
                    user_id=user_id,
                    username=user.username,
                    message=message.strip()
                )

                db.add(chat_message)
                await db.commit()
                await db.refresh(chat_message)

                await chat_manager.broadcast(match_id, {
                    "type": "chat_message",
                    "id": chat_message.id,
                    "username": chat_message.username,
                    "message": chat_message.message,
                    "created_at": chat_message.created_at.isoformat()
                })

    except WebSocketDisconnect:
        print("CHAT USER DISCONNECTED", flush=True)

    finally:
        chat_manager.disconnect(match_id, websocket)
