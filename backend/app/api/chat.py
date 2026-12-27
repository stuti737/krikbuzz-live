from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.database import get_db
from backend.app.core.dependencies import get_current_user
from backend.app.models.chat_message import ChatMessage
from backend.app.models.match import Match
from backend.app.services.chat_moderation import moderate_message
from backend.app.services.chat_rate_limit import check_rate_limit


router = APIRouter(prefix="/api/matches", tags=["Fan Chat"])


class ChatMessageCreate(BaseModel):
    message: str = Field(min_length=1, max_length=500)


class ChatMessageResponse(BaseModel):
    id: int
    username: str
    message: str
    created_at: datetime

    class Config:
        from_attributes = True


@router.post("/{match_id}/chat", response_model=ChatMessageResponse)
async def send_chat_message(
    match_id: int,
    data: ChatMessageCreate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    match = await db.get(Match, match_id)

    if not match:
        raise HTTPException(status_code=404, detail="Match not found")

    if not check_rate_limit(current_user.id):
        raise HTTPException(
            status_code=429,
            detail="Message limit reached. Try again in a few seconds."
        )

    allowed = await moderate_message(data.message)

    if not allowed:
        raise HTTPException(
            status_code=400,
            detail="Message blocked by chat moderation."
        )

    chat_message = ChatMessage(
        match_id=match_id,
        user_id=current_user.id,
        username=current_user.username,
        message=data.message.strip()
    )

    db.add(chat_message)
    await db.commit()
    await db.refresh(chat_message)

    return chat_message


@router.get("/{match_id}/chat", response_model=list[ChatMessageResponse])
async def get_chat_messages(
    match_id: int,
    db: AsyncSession = Depends(get_db)
):
    match = await db.get(Match, match_id)

    if not match:
        raise HTTPException(status_code=404, detail="Match not found")

    result = await db.execute(
        select(ChatMessage)
        .where(ChatMessage.match_id == match_id)
        .order_by(ChatMessage.id.desc())
        .limit(100)
    )

    messages = result.scalars().all()

    return list(reversed(messages))