
from google import genai
from sqlalchemy import select

from backend.app.core.config import settings
from backend.app.core.database import AsyncSessionLocal
from backend.app.models.ball_event import BallEvent
from backend.app.websockets.manager import manager


async def generate_commentary(
    batter: str,
    bowler: str,
    runs: int,
    extras: int,
    is_wicket: bool,
    over_number: int,
    ball_number: int
):
    if not settings.GEMINI_API_KEY:
        return "Delivery recorded."

    prompt = f"""
    You are a professional cricket commentator.

    Write one short, exciting commentary sentence.

    Batter: {batter}
    Bowler: {bowler}
    Batter runs: {runs}
    Extras: {extras}
    Wicket: {is_wicket}
    Over: {over_number}.{ball_number}

    Keep it under 25 words.
    Do not invent shots, field placements,
    match events, or details not provided.
    """

    try:
        client = genai.Client(
            api_key=settings.GEMINI_API_KEY
        )

        response = await client.aio.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )

        return response.text.strip() if response.text else "Delivery recorded."

    except Exception:
        return "Delivery recorded. AI commentary unavailable."


async def generate_and_save_commentary(
    event_id: int,
    match_id: int,
    sequence_number: int,
    batter: str,
    bowler: str,
    runs: int,
    extras: int,
    is_wicket: bool,
    over_number: int,
    ball_number: int
):
    commentary = await generate_commentary(
        batter=batter,
        bowler=bowler,
        runs=runs,
        extras=extras,
        is_wicket=is_wicket,
        over_number=over_number,
        ball_number=ball_number
    )

    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(BallEvent).where(BallEvent.id == event_id)
        )

        event = result.scalar_one_or_none()

        if event is None:
            return

        event.commentary = commentary
        await db.commit()

    await manager.broadcast(
        match_id,
        {
            "type": "commentary_update",
            "sequence_number": sequence_number,
            "commentary": commentary
        }
    )
