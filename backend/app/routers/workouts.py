from datetime import UTC, datetime
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.dependencies import error_detail, get_current_user, get_db
from app.models.user_profile import DeloadEvent
from app.models.workout import WorkoutSession
from app.schemas.workout import (
    FinishWorkoutRequest,
    FinishWorkoutResponse,
    StartWorkoutRequest,
    WorkoutSessionResponse,
)

router = APIRouter(prefix="/api/v1/workouts", tags=["Workouts"])


def is_strictly_decreasing(values: list[float]) -> bool:
    if len(values) < 3:
        return False
    return all(values[index - 1] < values[index] for index in range(1, len(values)))


def has_decreasing_trend(values: list[float]) -> bool:
    upper_bound = min(5, len(values))
    for window_size in range(3, upper_bound + 1):
        if is_strictly_decreasing(values[:window_size]):
            return True
    return False


def should_trigger_deload(db: Session, user_id: UUID) -> bool:
    recent_sessions = db.scalars(
        select(WorkoutSession)
        .where(
            WorkoutSession.user_id == user_id,
            WorkoutSession.status == "completed",
        )
        .order_by(WorkoutSession.started_at.desc(), WorkoutSession.created_at.desc())
        .limit(5)
    ).all()

    if len(recent_sessions) < 3:
        return False

    total_volumes = [float(session.total_volume or 0.0) for session in recent_sessions]
    total_sets = [float(session.total_sets or 0) for session in recent_sessions]

    return has_decreasing_trend(total_volumes) or has_decreasing_trend(total_sets)


@router.post("/start", response_model=WorkoutSessionResponse)
def start_workout(
    payload: StartWorkoutRequest | None = None,
    current_user: dict[str, UUID] = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> WorkoutSession:
    user_id = current_user["sub"]

    active_session = db.scalar(
        select(WorkoutSession)
        .where(
            WorkoutSession.user_id == user_id,
            WorkoutSession.status == "active",
        )
        .order_by(WorkoutSession.started_at.desc())
        .limit(1)
    )
    if active_session is not None:
        return active_session

    session = WorkoutSession(
        user_id=user_id,
        name=payload.name if payload is not None else None,
        started_at=datetime.now(UTC).replace(tzinfo=None),
        status="active",
        total_volume=0,
        total_sets=0,
        is_deload=False,
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


@router.post("/{workout_id}/finish", response_model=FinishWorkoutResponse)
def finish_workout(
    workout_id: UUID,
    payload: FinishWorkoutRequest | None = None,
    current_user: dict[str, UUID] = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> FinishWorkoutResponse:
    user_id = current_user["sub"]

    session = db.get(WorkoutSession, workout_id)
    if session is None or session.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=error_detail(code="NOT_FOUND", message="Workout session not found."),
        )
    if session.status != "active":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_detail(
                code="VALIDATION_ERROR",
                message="Only active sessions can be finished.",
                field="workout_id",
            ),
        )

    ended_at = datetime.now(UTC).replace(tzinfo=None)
    session.status = "completed"
    session.ended_at = ended_at
    session.ai_narrative = "Generating..."

    if payload is not None and payload.stimulus_rating is not None:
        session.stimulus_rating = payload.stimulus_rating

    db.flush()

    deload_detected = should_trigger_deload(db, user_id)
    if deload_detected:
        db.add(
            DeloadEvent(
                user_id=user_id,
                detected_at=ended_at,
                dismissed=False,
                accepted=False,
            )
        )

    db.commit()
    db.refresh(session)

    return FinishWorkoutResponse(
        id=session.id,
        status=session.status or "completed",
        ended_at=session.ended_at or ended_at,
        total_sets=int(session.total_sets or 0),
        total_volume=float(session.total_volume or 0.0),
        deload_detected=deload_detected,
    )
