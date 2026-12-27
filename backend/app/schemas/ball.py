
from datetime import datetime
from typing import Literal

from pydantic import (
    BaseModel, ConfigDict, Field, model_validator
)


ExtraType = Literal[
    "none",
    "wide",
    "no_ball",
    "bye",
    "leg_bye"
]


class BallCreate(BaseModel):

    innings: int = Field(ge=1)

    # Kept temporarily for compatibility.
    # The backend calculates their actual values.
    over_number: int = Field(ge=0)
    ball_number: int = Field(ge=1)

    batting_team: str
    batter: str
    bowler: str

    runs: int = Field(default=0, ge=0)
    extras: int = Field(default=0, ge=0)

    extra_type: ExtraType = "none"

    is_wicket: bool = False
    commentary: str | None = None

    @model_validator(mode="after")
    def validate_extras(self):
        if self.extra_type in ("wide", "no_ball") and self.extras < 1:
            raise ValueError(
                "Wide and no-ball deliveries must include at least 1 extra run."
            )

        if self.extra_type in ("bye", "leg_bye") and self.extras < 1:
            raise ValueError(
                "Bye and leg-bye deliveries must include extra runs."
            )

        return self


class BallResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    match_id: int
    sequence_number: int

    innings: int
    over_number: int
    ball_number: int

    batting_team: str
    batter: str
    bowler: str

    runs: int
    extras: int
    extra_type: str
    is_legal_ball: bool

    is_wicket: bool
    commentary: str | None

    created_at: datetime
