
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.database import get_db
from backend.app.core.dependencies import get_current_user
from backend.app.models.user import User
from backend.app.services.match_qa import answer_match_question


router = APIRouter(
    prefix="/api/matches",
    tags=["Ask the Match"]
)


class MatchQuestion(BaseModel):
    question: str = Field(min_length=3, max_length=500)


class MatchAnswer(BaseModel):
    answer: str


@router.post("/{match_id}/ask", response_model=MatchAnswer)
async def ask_match(
    match_id: int,
    data: MatchQuestion,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        answer = await answer_match_question(
            db=db,
            match_id=match_id,
            question=data.question
        )

        return {"answer": answer}

    except Exception as e:
        print("ASK THE MATCH ERROR:", repr(e))

    raise HTTPException(
        status_code=500,
        detail="Unable to process your question right now."
    )
