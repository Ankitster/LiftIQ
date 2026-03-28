from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class ExerciseListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    canonical_name: str
    primary_muscle: str | None
    category: str | None
    movement_pattern: str | None
    typical_rep_min: int | None
    typical_rep_max: int | None


class ExerciseFormCue(BaseModel):
    type: str | None
    content: str | None
    order_index: int | None


class ExerciseSubstitution(BaseModel):
    id: UUID
    canonical_name: str
    priority: int | None


class ExerciseDetail(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    canonical_name: str
    primary_muscle: str | None
    secondary_muscles: list[str] | None
    category: str | None
    movement_pattern: str | None
    typical_rep_min: int | None
    typical_rep_max: int | None
    progression_type: str | None
    weight_increment: float | None
    fatigue_profile: str | None
    progression_speed: str | None
    equipment: list[str] | None
    form_cues: list[ExerciseFormCue]
    substitutions: list[ExerciseSubstitution]


class LastPerformanceSet(BaseModel):
    weight: float | None
    reps: int | None
    is_failure: bool
    rpe: float | None


class LastPerformanceResponse(BaseModel):
    exercise_id: UUID
    last_performed_at: datetime | None
    sets: list[LastPerformanceSet]


class PRValue(BaseModel):
    value: float
    achieved_at: datetime | None


class RepPR(BaseModel):
    reps: int
    value: float
    achieved_at: datetime | None


class PersonalRecordsResponse(BaseModel):
    exercise_id: UUID
    estimated_1rm: PRValue | None
    rep_prs: list[RepPR]
