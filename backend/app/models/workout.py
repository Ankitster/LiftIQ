from __future__ import annotations

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    Text,
    desc,
    text,
)
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class WorkoutSession(Base):
    __tablename__ = "workout_sessions"
    __table_args__ = (
        Index("idx_sessions_user", "user_id"),
        Index("idx_sessions_user_date", "user_id", desc("started_at")),
    )

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), nullable=False)
    name: Mapped[str | None] = mapped_column(Text)
    started_at: Mapped[datetime | None] = mapped_column(DateTime)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime)
    status: Mapped[str | None] = mapped_column(Text)
    stimulus_rating: Mapped[str | None] = mapped_column(Text)
    is_deload: Mapped[bool] = mapped_column(Boolean, server_default=text("FALSE"), nullable=False)
    total_volume: Mapped[float | None] = mapped_column(Float)
    total_sets: Mapped[int | None] = mapped_column(Integer)
    ai_narrative: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=text("NOW()"), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=text("NOW()"), nullable=False)
    client_updated_at: Mapped[datetime | None] = mapped_column(DateTime)
    is_synced: Mapped[bool] = mapped_column(Boolean, server_default=text("FALSE"), nullable=False)
    exercises: Mapped[list["WorkoutExercise"]] = relationship(
        "WorkoutExercise",
        back_populates="session",
        cascade="all, delete-orphan",
    )


class WorkoutExercise(Base):
    __tablename__ = "workout_exercises"
    __table_args__ = (Index("idx_exercises_session", "session_id"),)

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    session_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("workout_sessions.id", ondelete="CASCADE"),
    )
    exercise_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True), ForeignKey("exercises.id"))
    order_index: Mapped[int | None] = mapped_column(Integer)
    is_substituted: Mapped[bool] = mapped_column(Boolean, server_default=text("FALSE"), nullable=False)
    original_exercise_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True), ForeignKey("exercises.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=text("NOW()"), nullable=False)
    client_updated_at: Mapped[datetime | None] = mapped_column(DateTime)
    session: Mapped[WorkoutSession] = relationship("WorkoutSession", back_populates="exercises")
    sets: Mapped[list["WorkoutSet"]] = relationship(
        "WorkoutSet",
        back_populates="workout_exercise",
        cascade="all, delete-orphan",
    )


class WorkoutSet(Base):
    __tablename__ = "workout_sets"
    __table_args__ = (
        Index("idx_sets_exercise", "workout_exercise_id"),
        Index("idx_sets_progress", "workout_exercise_id", desc("created_at")),
        Index("idx_sets_unsynced", "is_synced", postgresql_where=text("is_synced = FALSE")),
    )

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    client_set_id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), unique=True, nullable=False)
    workout_exercise_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("workout_exercises.id", ondelete="CASCADE"),
    )
    set_number: Mapped[int | None] = mapped_column(Integer)
    weight: Mapped[float | None] = mapped_column(Float)
    reps: Mapped[int | None] = mapped_column(Integer)
    is_failure: Mapped[bool] = mapped_column(Boolean, server_default=text("FALSE"), nullable=False)
    is_warmup: Mapped[bool] = mapped_column(Boolean, server_default=text("FALSE"), nullable=False)
    rpe: Mapped[float | None] = mapped_column(Float)
    notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=text("NOW()"), nullable=False)
    client_updated_at: Mapped[datetime | None] = mapped_column(DateTime)
    is_synced: Mapped[bool] = mapped_column(Boolean, server_default=text("FALSE"), nullable=False)
    workout_exercise: Mapped[WorkoutExercise] = relationship("WorkoutExercise", back_populates="sets")
