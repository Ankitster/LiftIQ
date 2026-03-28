from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.dependencies import get_current_user, get_db
from app.models.user_profile import UserProfile
from app.schemas.profile import ProfileCreate, ProfileResponse

router = APIRouter(prefix="/api/v1/profile", tags=["Profile"])


@router.get("", response_model=ProfileResponse)
def get_profile(
    current_user: dict[str, UUID] = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UserProfile:
    user_id = current_user["user_id"]
    profile = db.scalar(select(UserProfile).where(UserProfile.user_id == user_id))
    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found.",
        )

    return profile


@router.post("", response_model=ProfileResponse)
def upsert_profile(
    payload: ProfileCreate,
    current_user: dict[str, UUID] = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UserProfile:
    user_id = current_user["user_id"]
    existing_profiles = db.scalars(
        select(UserProfile).where(UserProfile.user_id == user_id).order_by(UserProfile.created_at.asc())
    ).all()

    if existing_profiles:
        profile = existing_profiles[0]
        for duplicate_profile in existing_profiles[1:]:
            db.delete(duplicate_profile)
    else:
        profile = UserProfile(user_id=user_id)
        db.add(profile)

    updates = payload.model_dump(exclude_unset=True)
    for field_name, field_value in updates.items():
        setattr(profile, field_name, field_value)

    db.commit()
    db.refresh(profile)
    return profile
