from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import error_detail, get_current_user_id
from app.dependencies.db import get_db
from app.models.user_profile import OnboardingState, UserProfile
from app.schemas.onboarding import (
    OnboardingCompleteRequest,
    OnboardingCompleteResponse,
    OnboardingStatusResponse,
    SuggestedTemplate,
)

router = APIRouter(prefix="/api/v1/onboarding", tags=["Onboarding"])


def build_suggested_template(goal: str, days_per_week: int) -> SuggestedTemplate | None:
    normalized_goal = goal.strip().lower()
    if normalized_goal == "hypertrophy" and days_per_week >= 4:
        return SuggestedTemplate(id=str(uuid4()), name="Push / Pull / Legs")
    if normalized_goal == "strength":
        return SuggestedTemplate(id=str(uuid4()), name="Upper / Lower")
    return None


@router.get("/status", response_model=OnboardingStatusResponse)
def get_onboarding_status(
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
) -> OnboardingStatusResponse:
    onboarding_state = db.scalar(select(OnboardingState).where(OnboardingState.user_id == user_id))
    if onboarding_state is None:
        return OnboardingStatusResponse(completed=False)

    return OnboardingStatusResponse(completed=bool(onboarding_state.completed))


@router.post("/complete", response_model=OnboardingCompleteResponse)
def complete_onboarding(
    payload: OnboardingCompleteRequest,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
) -> OnboardingCompleteResponse:
    if payload.days_per_week <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_detail(
                code="VALIDATION_ERROR",
                message="days_per_week must be greater than 0.",
                field="days_per_week",
            ),
        )
    if payload.unit_system not in {"kg", "lbs"}:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_detail(
                code="VALIDATION_ERROR",
                message="unit_system must be either 'kg' or 'lbs'.",
                field="unit_system",
            ),
        )
    if not payload.goal.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_detail(
                code="VALIDATION_ERROR",
                message="goal must not be empty.",
                field="goal",
            ),
        )

    profile_rows = db.scalars(
        select(UserProfile).where(UserProfile.user_id == user_id).order_by(UserProfile.created_at.asc())
    ).all()

    if profile_rows:
        profile = profile_rows[0]
        for duplicate_profile in profile_rows[1:]:
            db.delete(duplicate_profile)
    else:
        profile = UserProfile(user_id=user_id)
        db.add(profile)

    profile.goal = payload.goal
    profile.experience_level = payload.experience_level
    profile.days_per_week = payload.days_per_week
    profile.unit_system = payload.unit_system

    onboarding_state = db.get(OnboardingState, user_id)
    if onboarding_state is None:
        onboarding_state = OnboardingState(user_id=user_id)
        db.add(onboarding_state)

    onboarding_state.completed = True
    onboarding_state.completed_at = datetime.now(UTC).replace(tzinfo=None)

    db.commit()
    db.refresh(onboarding_state)

    suggested_template = build_suggested_template(payload.goal, payload.days_per_week)
    completed_at = onboarding_state.completed_at or datetime.now(UTC).replace(tzinfo=None)

    return OnboardingCompleteResponse(
        completed=True,
        completed_at=completed_at,
        suggested_template=suggested_template,
    )

