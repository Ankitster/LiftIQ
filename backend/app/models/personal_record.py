from __future__ import annotations

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import DateTime, Float, ForeignKey, Index, Integer, Text, text
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class PersonalRecord(Base):
    __tablename__ = "personal_records"
    __table_args__ = (
        Index(
            "unique_rep_pr",
            "user_id",
            "exercise_id",
            "type",
            "reps",
            unique=True,
            postgresql_where=text("reps IS NOT NULL"),
        ),
        Index(
            "unique_1rm_pr",
            "user_id",
            "exercise_id",
            "type",
            unique=True,
            postgresql_where=text("reps IS NULL"),
        ),
    )

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("auth.users.id", ondelete="CASCADE"),
    )
    exercise_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True), ForeignKey("exercises.id"))
    type: Mapped[str | None] = mapped_column(Text)
    value: Mapped[float | None] = mapped_column(Float)
    reps: Mapped[int | None] = mapped_column(Integer)
    achieved_at: Mapped[datetime | None] = mapped_column(DateTime)
