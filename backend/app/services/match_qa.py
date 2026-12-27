
from google import genai
from sqlalchemy import select

from backend.app.core.config import settings
from backend.app.models.match import Match
from backend.app.models.ball_event import BallEvent


async def answer_match_question(db, match_id: int, question: str):

    # Fetch match
    match_result = await db.execute(
        select(Match).where(Match.id == match_id)
    )
    match = match_result.scalar_one_or_none()

    if match is None:
        return "Match not found."

    # Fetch stored ball events
    events_result = await db.execute(
        select(BallEvent)
        .where(BallEvent.match_id == match_id)
        .order_by(BallEvent.sequence_number)
    )

    events = events_result.scalars().all()

    if not events:
        return "No ball-by-ball data is available for this match yet."

    # Prepare match data from database
    match_data = []

    for event in events:
        match_data.append({
            "innings": event.innings,
            "over": event.over_number,
            "ball": event.ball_number,
            "batting_team": event.batting_team,
            "batter": event.batter,
            "bowler": event.bowler,
            "runs": event.runs,
            "extras": event.extras,
            "wicket": event.is_wicket
        })

    if not settings.GEMINI_API_KEY:
        return "AI service is not configured."

    prompt = f"""
    You are Krikbuzz's cricket match assistant.

    Answer the user's question using ONLY the database
    information provided below.

    Match:
    {match.team_a} vs {match.team_b}

    Venue:
    {match.venue}

    Stored ball-by-ball records:
    {match_data}

    User question:
    {question}

    Rules:
    1. Never invent runs, wickets, players or statistics.
    2. Calculate answers only from the supplied records.
    3. If the information is insufficient, clearly say so.
    4. Keep the answer short and easy to understand.
    """

    try:
        client = genai.Client(
            api_key=settings.GEMINI_API_KEY
        )

        response = await client.aio.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )

        return (
            response.text.strip()
            if response.text
            else "I couldn't generate an answer."
        )

    except Exception:
        return "The AI service is temporarily unavailable."
