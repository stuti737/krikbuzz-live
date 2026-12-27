from typing import Literal
from datetime import datetime

from pydantic import BaseModel, Field, ConfigDict


class PredictionCreate(BaseModel):
    innings: int = Field(ge=1)
    over_number: int = Field(ge=0)

    predicted_category: Literal[
        "0-5",
        "6-10",
        "11+"
    ]


class PredictionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    match_id: int
    user_id: int
    innings: int
    over_number: int
    predicted_category: str
    actual_category: str | None
    points: int
    created_at: datetime