
from datetime import datetime, timezone

from sqlalchemy import (
    Integer, String, DateTime, ForeignKey,
    Boolean, UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.core.database import Base


class BallEvent(Base):
    __tablename__ = "ball_events"

    __table_args__ = (
        UniqueConstraint(
            "match_id", "sequence_number",
            name="uq_match_sequence"
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True, index=True
    )

    match_id: Mapped[int] = mapped_column(
        ForeignKey("matches.id"), index=True
    )

    sequence_number: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    innings: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    over_number: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    ball_number: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    batting_team: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    batter: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    bowler: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    runs: Mapped[int] = mapped_column(
        Integer, default=0
    )

    extras: Mapped[int] = mapped_column(
        Integer, default=0
    )

    extra_type: Mapped[str] = mapped_column(
        String(20), default="none", nullable=False
    )

    is_legal_ball: Mapped[bool] = mapped_column(
        Boolean, default=True, nullable=False
    )

    is_wicket: Mapped[bool] = mapped_column(
        Boolean, default=False
    )

    commentary: Mapped[str | None] = mapped_column(
        String(500), nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )
