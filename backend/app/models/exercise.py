from __future__ import annotations

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import Float, ForeignKey, Index, Integer, Text, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import ARRAY, UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Exercise(Base):
    __tablename__ = "exercises"
    __table_args__ = (Index("idx_exercise_canonical", "canonical_name"),)

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    canonical_name: Mapped[str] = mapped_column(Text, nullable=False)
    primary_muscle: Mapped[str | None] = mapped_column(Text)
    secondary_muscles: Mapped[list[str] | None] = mapped_column(ARRAY(Text))
    category: Mapped[str | None] = mapped_column(Text)
    movement_pattern: Mapped[str | None] = mapped_column(Text)
    typical_rep_min: Mapped[int | None] = mapped_column(Integer)
    typical_rep_max: Mapped[int | None] = mapped_column(Integer)
    progression_type: Mapped[str | None] = mapped_column(Text)
    weight_increment: Mapped[float | None] = mapped_column(Float)
    fatigue_profile: Mapped[str | None] = mapped_column(Text)
    progression_speed: Mapped[str | None] = mapped_column(Text)
    equipment: Mapped[list[str] | None] = mapped_column(ARRAY(Text))
    created_at: Mapped[datetime] = mapped_column(server_default=func.now(), nullable=False)


class ExerciseSynonym(Base):
    __tablename__ = "exercise_synonyms"
    __table_args__ = (Index("idx_synonyms", "synonym"),)

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    exercise_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("exercises.id", ondelete="CASCADE"),
    )
    synonym: Mapped[str] = mapped_column(Text, nullable=False)


class ExerciseSubstitution(Base):
    __tablename__ = "exercise_substitutions"
    __table_args__ = (
        UniqueConstraint("exercise_id", "substitute_exercise_id", name="unique_substitution"),
    )

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    exercise_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("exercises.id", ondelete="CASCADE"),
    )
    substitute_exercise_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("exercises.id", ondelete="CASCADE"),
    )
    priority: Mapped[int | None] = mapped_column(Integer)


class ExerciseFormCue(Base):
    __tablename__ = "exercise_form_cues"

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    exercise_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("exercises.id", ondelete="CASCADE"),
    )
    type: Mapped[str | None] = mapped_column(Text)
    content: Mapped[str | None] = mapped_column(Text)
    order_index: Mapped[int | None] = mapped_column(Integer)
