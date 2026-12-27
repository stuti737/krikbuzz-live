from datetime import datetime, timezone

from sqlalchemy import (
    Integer,
    String,
    DateTime,
    ForeignKey,
    UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.core.database import Base


class Prediction(Base):
    __tablename__ = "predictions"

    __table_args__ = (
        UniqueConstraint(
            "match_id",
            "user_id",
            "innings",
            "over_number",
            name="uq_user_match_over_prediction"
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )

    match_id: Mapped[int] = mapped_column(
        ForeignKey("matches.id"),
        nullable=False,
        index=True
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    innings: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    over_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    predicted_category: Mapped[str] = mapped_column(
        String(10),
        nullable=False
    )

    actual_category: Mapped[str | None] = mapped_column(
        String(10),
        nullable=True
    )

    points: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )