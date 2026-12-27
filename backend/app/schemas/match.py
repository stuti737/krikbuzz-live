
from datetime import datetime
from pydantic import BaseModel, ConfigDict


class MatchCreate(BaseModel):
    team_a: str
    team_b: str
    venue: str | None = None


class MatchResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    team_a: str
    team_b: str
    venue: str | None
    status: str
    current_innings: int
    last_sequence_number: int
    created_at: datetime


class ScoreResponse(BaseModel):
    match_id: int
    innings: int
    total_runs: int
    wickets: int
    last_sequence_number: int
