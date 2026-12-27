from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.database import get_db
from backend.app.core.dependencies import get_current_user
from backend.app.models.user import User
from backend.app.models.prediction import Prediction
from backend.app.schemas.prediction import (
    PredictionCreate,
    PredictionResponse
)
from backend.app.services.predictions import create_prediction


router = APIRouter(
    prefix="/api/matches",
    tags=["Predictions"]
)


@router.post(
    "/{match_id}/predictions",
    response_model=PredictionResponse
)
async def submit_prediction(
    match_id: int,
    data: PredictionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        return await create_prediction(
            db,
            match_id,
            data,
            current_user
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@router.get(
    "/{match_id}/predictions/me",
    response_model=list[PredictionResponse]
)
async def get_my_predictions(
    match_id: int,
    innings: int = Query(default=1, ge=1),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(
        select(Prediction).where(
            Prediction.match_id == match_id,
            Prediction.user_id == current_user.id,
            Prediction.innings == innings
        ).order_by(Prediction.over_number)
    )

    return result.scalars().all()