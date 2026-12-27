from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.prediction import Prediction
from backend.app.models.ball_event import BallEvent


CATEGORIES = ["0-5", "6-10", "11+"]


def get_category(total_runs: int) -> str:
    if total_runs <= 5:
        return "0-5"
    elif total_runs <= 10:
        return "6-10"
    return "11+"


def calculate_points(
    predicted: str,
    actual: str
) -> int:
    predicted_index = CATEGORIES.index(predicted)
    actual_index = CATEGORIES.index(actual)

    difference = abs(predicted_index - actual_index)

    if difference == 0:
        return 10
    elif difference == 1:
        return 3

    return 0


async def settle_over_predictions(
    db: AsyncSession,
    match_id: int,
    innings: int,
    over_number: int
):
    result = await db.execute(
        select(BallEvent).where(
            BallEvent.match_id == match_id,
            BallEvent.innings == innings,
            BallEvent.over_number == over_number
        )
    )

    balls = result.scalars().all()

    legal_balls = sum(
        1 for ball in balls if ball.is_legal_ball
    )

    # Only settle after six legal deliveries
    if legal_balls < 6:
        return

    total_runs = sum(
        ball.runs + ball.extras for ball in balls
    )

    actual_category = get_category(total_runs)

    result = await db.execute(
        select(Prediction).where(
            Prediction.match_id == match_id,
            Prediction.innings == innings,
            Prediction.over_number == over_number,
            Prediction.actual_category.is_(None)
        )
    )

    predictions = result.scalars().all()

    for prediction in predictions:
        prediction.actual_category = actual_category

        prediction.points = calculate_points(
            prediction.predicted_category,
            actual_category
        )

    await db.commit()