
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from fastapi import BackgroundTasks
from backend.app.services.ai_commentary import generate_and_save_commentary
from backend.app.core.dependencies import require_roles
from backend.app.models.user import User
from backend.app.core.database import get_db
from backend.app.models.ball_event import BallEvent
from backend.app.schemas.ball import BallCreate, BallResponse
from backend.app.services.scoring import add_ball_event
from backend.app.services.prediction_scoring import settle_over_predictions
from backend.app.websockets.manager import manager

router = APIRouter(prefix="/api/matches", tags=["Ball Events"])


@router.post("/{match_id}/balls", response_model=BallResponse)
async def submit_ball(
    match_id: int,
    data: BallCreate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(
        require_roles("scorer", "admin")
    )
):
    try:
        event = await add_ball_event(
            db=db,
            match_id=match_id,
            **data.model_dump()
        )

        # Settle predictions when an over is completed
        await settle_over_predictions(
            db=db,
            match_id=match_id,
            innings=event.innings,
            over_number=event.over_number
        )

        background_tasks.add_task(
    generate_and_save_commentary,
    event_id=event.id,
    match_id=match_id,
    sequence_number=event.sequence_number,
    batter=event.batter,
    bowler=event.bowler,
    runs=event.runs,
    extras=event.extras,
    is_wicket=event.is_wicket,
    over_number=event.over_number,
    ball_number=event.ball_number
)

        event_data = BallResponse.model_validate(event).model_dump(
            mode="json"
        )

        await manager.broadcast(match_id, event_data)

        return event

    except ValueError as error:
        message = str(error)
        status_code = 404 if message == "Match not found" else 409
        raise HTTPException(status_code, message)


@router.get("/{match_id}/events", response_model=list[BallResponse])
async def get_events(
    match_id: int,
    after_sequence: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(BallEvent)
        .where(
            BallEvent.match_id == match_id,
            BallEvent.sequence_number > after_sequence
        )
        .order_by(BallEvent.sequence_number)
    )

    return result.scalars().all()
