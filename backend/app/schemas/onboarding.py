from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class OnboardingStatusResponse(BaseModel):
    completed: bool


class OnboardingCompleteRequest(BaseModel):
    goal: str
    experience_level: str
    days_per_week: int
    unit_system: str


class SuggestedTemplate(BaseModel):
    id: str
    name: str


class OnboardingCompleteResponse(BaseModel):
    completed: bool
    completed_at: datetime
    suggested_template: SuggestedTemplate | None
