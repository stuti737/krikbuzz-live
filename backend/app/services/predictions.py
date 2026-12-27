from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.match import Match
from backend.app.models.ball_event import BallEvent
from backend.app.models.prediction import Prediction
from backend.app.models.user import User
from backend.app.schemas.prediction import PredictionCreate


async def create_prediction(
    db: AsyncSession,
    match_id: int,
    data: PredictionCreate,
    user: User
):
    # Check whether match exists
    result = await db.execute(
        select(Match).where(Match.id == match_id)
    )
    match = result.scalar_one_or_none()

    if not match:
        raise ValueError("Match not found")

    if data.innings != match.current_innings:
        raise ValueError("Invalid innings")

    # Count legal deliveries in this innings
    result = await db.execute(
        select(func.count(BallEvent.id)).where(
            BallEvent.match_id == match_id,
            BallEvent.innings == data.innings,
            BallEvent.is_legal_ball == True
        )
    )
    legal_balls = result.scalar_one()

    current_over = legal_balls // 6

    # Check whether the current over has started
    result = await db.execute(
        select(BallEvent.id).where(
            BallEvent.match_id == match_id,
            BallEvent.innings == data.innings,
            BallEvent.over_number == current_over
        ).limit(1)
    )

    over_started = result.scalar_one_or_none() is not None

    target_over = (
        current_over + 1 if over_started else current_over
    )

    if data.over_number != target_over:
        raise ValueError(
            f"Predictions are currently open for over {target_over + 1}"
        )

    # Prevent duplicate predictions
    result = await db.execute(
        select(Prediction).where(
            Prediction.match_id == match_id,
            Prediction.user_id == user.id,
            Prediction.innings == data.innings,
            Prediction.over_number == data.over_number
        )
    )

    if result.scalar_one_or_none():
        raise ValueError("You have already predicted for this over")

    prediction = Prediction(
        match_id=match_id,
        user_id=user.id,
        innings=data.innings,
        over_number=data.over_number,
        predicted_category=data.predicted_category
    )

    db.add(prediction)
    await db.commit()
    await db.refresh(prediction)

    return prediction