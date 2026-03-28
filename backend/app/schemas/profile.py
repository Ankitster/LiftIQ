from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class ProfileCreate(BaseModel):
    name: str | None = None
    age: int | None = None
    gender: str | None = None
    height_cm: float | None = None
    weight_kg: float | None = None
    experience_level: str | None = None
    goal: str | None = None
    days_per_week: int | None = None
    unit_system: str | None = None


class ProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    name: str | None
    age: int | None
    gender: str | None
    height_cm: float | None
    weight_kg: float | None
    experience_level: str | None
    goal: str | None
    days_per_week: int | None
    unit_system: str | None
    created_at: datetime
    updated_at: datetime
