
from datetime import datetime, timezone

from sqlalchemy import String, DateTime, Integer
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.core.database import Base


class Match(Base):
    __tablename__ = "matches"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    team_a: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    team_b: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    venue: Mapped[str] = mapped_column(
        String(200), nullable=True
    )

    status: Mapped[str] = mapped_column(
        String(30), default="scheduled"
    )

    current_innings: Mapped[int] = mapped_column(
        Integer, default=1
    )

    last_sequence_number: Mapped[int] = mapped_column(
        Integer, default=0
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )
