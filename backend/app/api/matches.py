
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, func, cast, Integer
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.database import get_db
from backend.app.models.match import Match
from backend.app.models.ball_event import BallEvent
from backend.app.schemas.match import MatchCreate, MatchResponse, ScoreResponse

router = APIRouter(prefix="/api/matches", tags=["Matches"])


@router.post("/", response_model=MatchResponse)
async def create_match(
    data: MatchCreate,
    db: AsyncSession = Depends(get_db)
):
    match = Match(
        team_a=data.team_a,
        team_b=data.team_b,
        venue=data.venue,
        status="scheduled"
    )

    db.add(match)
    await db.commit()
    await db.refresh(match)

    return match


@router.patch("/{match_id}/start", response_model=MatchResponse)
async def start_match(
    match_id: int,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Match).where(Match.id == match_id)
    )
    match = result.scalar_one_or_none()

    if match is None:
        raise HTTPException(404, "Match not found")

    if match.status != "scheduled":
        raise HTTPException(409, "Match cannot be started")

    match.status = "live"

    await db.commit()
    await db.refresh(match)

    return match


@router.get("/{match_id}/score", response_model=ScoreResponse)
async def get_score(
    match_id: int,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Match).where(Match.id == match_id)
    )
    match = result.scalar_one_or_none()

    if match is None:
        raise HTTPException(404, "Match not found")

    score_result = await db.execute(
        select(
            func.coalesce(
                func.sum(BallEvent.runs + BallEvent.extras), 0
            ),
            func.coalesce(
                func.sum(cast(BallEvent.is_wicket, Integer)), 0
            )
        ).where(
            BallEvent.match_id == match_id,
            BallEvent.innings == match.current_innings
        )
    )

    total_runs, wickets = score_result.one()

    return ScoreResponse(
        match_id=match_id,
        innings=match.current_innings,
        total_runs=total_runs,
        wickets=wickets,
        last_sequence_number=match.last_sequence_number
    )
