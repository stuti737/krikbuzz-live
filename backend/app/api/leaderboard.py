from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.database import get_db
from backend.app.models.user import User
from backend.app.models.prediction import Prediction
from backend.app.schemas.leaderboard import LeaderboardEntry


router = APIRouter(
    prefix="/api/matches",
    tags=["Leaderboard"]
)


@router.get(
    "/{match_id}/leaderboard",
    response_model=list[LeaderboardEntry]
)
async def get_leaderboard(
    match_id: int,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(
            User.id,
            User.username,
            func.coalesce(
                func.sum(Prediction.points), 0
            ).label("total_points"),
            func.count(Prediction.id).label("predictions_made")
        )
        .join(Prediction, Prediction.user_id == User.id)
        .where(Prediction.match_id == match_id)
        .group_by(User.id, User.username)
        .order_by(
            func.sum(Prediction.points).desc(),
            User.username.asc()
        )
    )

    rows = result.all()

    leaderboard = []

    for index, row in enumerate(rows, start=1):
        leaderboard.append(
            LeaderboardEntry(
                rank=index,
                user_id=row.id,
                username=row.username,
                total_points=row.total_points,
                predictions_made=row.predictions_made
            )
        )

    return leaderboard