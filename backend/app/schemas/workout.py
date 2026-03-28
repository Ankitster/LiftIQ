from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class StartWorkoutRequest(BaseModel):
    name: str | None = None


class WorkoutSessionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    name: str | None
    started_at: datetime | None
    status: str | None


class LogSetRequest(BaseModel):
    session_id: UUID
    exercise_id: UUID
    weight: float
    reps: int
    is_failure: bool = False
    rpe: float | None = None
    notes: str | None = None


class LoggedSet(BaseModel):
    id: UUID
    weight: float
    reps: int
    set_number: int


class PRResponse(BaseModel):
    is_new_pr: bool
    type: str | None
    value: float | None


class LogSetResponse(BaseModel):
    set: LoggedSet
    pr: PRResponse


class FinishWorkoutRequest(BaseModel):
    stimulus_rating: str | None = None


class FinishWorkoutResponse(BaseModel):
    id: UUID
    status: str
    ended_at: datetime
    total_sets: int
    total_volume: float
    deload_detected: bool
