from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.security import get_current_user_id
from app.dependencies.db import get_db
from app.schemas.workout import (
    ActiveWorkoutResponse,
    FinishWorkoutRequest,
    FinishWorkoutResponse,
    StartWorkoutRequest,
    StartWorkoutResponse,
    WorkoutSummaryResponse,
)
from app.services.workout_service import (
    finish_workout,
    get_active_workout,
    get_workout_summary,
    start_workout,
)

router = APIRouter(prefix="/api/v1/workouts", tags=["Workouts"])


@router.post("/start", response_model=StartWorkoutResponse, status_code=status.HTTP_201_CREATED)
def start_workout_endpoint(
    payload: StartWorkoutRequest | None = None,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
) -> StartWorkoutResponse:
    return start_workout(db=db, user_id=user_id, payload=payload or StartWorkoutRequest())


@router.get("/active", response_model=ActiveWorkoutResponse | None)
def get_active_workout_endpoint(
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
) -> ActiveWorkoutResponse | None:
    return get_active_workout(db=db, user_id=user_id)


@router.get("/{id}/summary", response_model=WorkoutSummaryResponse)
def get_workout_summary_endpoint(
    id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
) -> WorkoutSummaryResponse:
    return get_workout_summary(db=db, user_id=user_id, workout_id=id)


@router.post("/{id}/finish", response_model=FinishWorkoutResponse)
def finish_workout_endpoint(
    id: UUID,
    payload: FinishWorkoutRequest | None = None,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
) -> FinishWorkoutResponse:
    return finish_workout(
        db=db,
        user_id=user_id,
        workout_id=id,
        payload=payload or FinishWorkoutRequest(),
    )

