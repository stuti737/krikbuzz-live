
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.match import Match
from backend.app.models.ball_event import BallEvent


async def add_ball_event(
    db: AsyncSession,
    match_id: int,
    innings: int,
    over_number: int,
    ball_number: int,
    batting_team: str,
    batter: str,
    bowler: str,
    runs: int = 0,
    extras: int = 0,
    extra_type: str = "none",
    is_wicket: bool = False,
    commentary: str | None = None,
):

    async with db.begin():

        result = await db.execute(
            select(Match)
            .where(Match.id == match_id)
            .with_for_update()
        )

        match = result.scalar_one_or_none()

        if match is None:
            raise ValueError("Match not found")

        if match.status != "live":
            raise ValueError("Match is not live")

        if innings != match.current_innings:
            raise ValueError("Invalid innings")

        # Count only legal deliveries in this innings.
        result = await db.execute(
            select(func.count())
            .select_from(BallEvent)
            .where(
                BallEvent.match_id == match_id,
                BallEvent.innings == innings,
                BallEvent.is_legal_ball.is_(True)
            )
        )

        legal_balls = result.scalar_one()

        # Calculate over and ball automatically.
        actual_over = legal_balls // 6
        actual_ball = (legal_balls % 6) + 1

        # Wide and no-ball do not count as legal deliveries.
        is_legal_ball = extra_type not in (
            "wide",
            "no_ball"
        )

        sequence_number = match.last_sequence_number + 1

        event = BallEvent(
            match_id=match_id,
            sequence_number=sequence_number,

            innings=innings,
            over_number=actual_over,
            ball_number=actual_ball,

            batting_team=batting_team,
            batter=batter,
            bowler=bowler,

            runs=runs,
            extras=extras,
            extra_type=extra_type,
            is_legal_ball=is_legal_ball,

            is_wicket=is_wicket,
            commentary=commentary,
        )

        match.last_sequence_number = sequence_number

        db.add(event)
        await db.flush()

    return event
