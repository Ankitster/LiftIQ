from __future__ import annotations

from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class LastPerformanceSet(BaseModel):
    weight: float | None
    reps: int | None


class LastPerformanceSummary(BaseModel):
    session_date: date
    sets: list[LastPerformanceSet]


class StartWorkoutExercise(BaseModel):
    workout_exercise_id: UUID
    exercise_id: UUID
    canonical_name: str
    order_index: int | None
    default_sets: int | None
    rest_seconds: int | None
    last_performance: LastPerformanceSummary | None


class StartWorkoutRequest(BaseModel):
    template_id: UUID | None = None


class StartWorkoutResponse(BaseModel):
    session_id: UUID
    name: str | None
    started_at: datetime | None
    exercises: list[StartWorkoutExercise]


class ActiveWorkoutResponse(BaseModel):
    session_id: UUID
    name: str | None
    started_at: datetime | None
    status: str
    exercise_count: int
    set_count: int
    elapsed_minutes: int


class FinishWorkoutRequest(BaseModel):
    stimulus_rating: str | None = None
    ended_at: datetime | None = None


class FinishWorkoutResponse(BaseModel):
    session_id: UUID
    total_volume: float
    total_sets: int
    duration_minutes: int
    narrative_status: str


class WorkoutSummarySet(BaseModel):
    id: UUID
    set_number: int | None
    weight: float | None
    reps: int | None
    rpe: float | None
    is_failure: bool
    is_warmup: bool


class WorkoutSummaryExercise(BaseModel):
    workout_exercise_id: UUID
    exercise_id: UUID | None
    canonical_name: str | None
    order_index: int | None
    is_substituted: bool
    sets: list[WorkoutSummarySet]


class WorkoutSummaryResponse(BaseModel):
    id: UUID
    name: str | None
    started_at: datetime | None
    ended_at: datetime | None
    status: str | None
    stimulus_rating: str | None
    total_volume: float | None
    total_sets: int | None
    ai_narrative: str | None
    exercises: list[WorkoutSummaryExercise]


class LogSetRequest(BaseModel):
    client_set_id: UUID
    workout_exercise_id: UUID
    set_number: int = Field(ge=1)
    weight: float = Field(ge=0)
    reps: int | None = Field(default=None, ge=0)
    is_failure: bool = False
    is_warmup: bool = False
    rpe: float | None = Field(default=None, ge=0, le=10)
    notes: str | None = None


class LoggedSet(BaseModel):
    id: UUID
    client_set_id: UUID
    set_number: int | None
    weight: float | None
    reps: int | None
    is_failure: bool
    is_warmup: bool
    rpe: float | None


class NextSuggestion(BaseModel):
    weight: float | None
    reps: int | None
    rationale: str | None


class PRDetected(BaseModel):
    type: str
    value: float
    previous_value: float | None
    delta_percent: float | None


class LogSetResponse(BaseModel):
    set: LoggedSet
    next_suggestion: NextSuggestion
    pr_detected: PRDetected | None


class WorkoutSessionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    name: str | None
    started_at: datetime | None
    status: str | None

