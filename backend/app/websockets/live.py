from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.database import AsyncSessionLocal
from backend.app.models.ball_event import BallEvent
from backend.app.schemas.ball import BallResponse
from backend.app.websockets.manager import manager

router = APIRouter(tags=["Live WebSocket"])


@router.websocket("/ws/matches/{match_id}")
async def match_live(websocket: WebSocket, match_id: int):

    await websocket.accept()

    try:
        # Receive the last sequence number from the client
        client_data = await websocket.receive_json()

        last_sequence = int(client_data.get("last_sequence", 0))

        if last_sequence < 0:
            await websocket.close(code=1008)
            return

        async with AsyncSessionLocal() as db:

            # Lock this match while replaying and registering
            async with manager.get_match_lock(match_id):

                result = await db.execute(
                    select(BallEvent)
                    .where(
                        BallEvent.match_id == match_id,
                        BallEvent.sequence_number > last_sequence
                    )
                    .order_by(BallEvent.sequence_number)
                )

                events = result.scalars().all()

                # Send missed events first
                for event in events:
                    event_data = BallResponse.model_validate(
                        event
                    ).model_dump(mode="json")

                    await websocket.send_json(event_data)

                # Register for future live events
                manager.register(match_id, websocket)

        # Keep the connection alive
        while True:
            await websocket.receive_text()

    except WebSocketDisconnect:
        manager.disconnect(match_id, websocket)

    except Exception as error:
        print("WebSocket error:", error)
        manager.disconnect(match_id, websocket)
        await websocket.close()