from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import error_detail
from app.models.workout import WorkoutExercise, WorkoutSession, WorkoutSet
from app.schemas.workout import LogSetRequest, LogSetResponse, LoggedSet
from app.services.pr_service import detect_and_upsert_pr
from app.services.rule_engine import build_next_suggestion


def _utc_now_naive() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


def _serialize_logged_set(workout_set: WorkoutSet) -> LoggedSet:
    return LoggedSet(
        id=workout_set.id,
        client_set_id=workout_set.client_set_id,
        set_number=workout_set.set_number,
        weight=workout_set.weight,
        reps=workout_set.reps,
        is_failure=workout_set.is_failure,
        is_warmup=workout_set.is_warmup,
        rpe=workout_set.rpe,
    )


def log_set(db: Session, user_id: UUID, payload: LogSetRequest) -> LogSetResponse:
    existing_set = db.scalar(
        select(WorkoutSet)
        .join(WorkoutExercise, WorkoutExercise.id == WorkoutSet.workout_exercise_id)
        .join(WorkoutSession, WorkoutSession.id == WorkoutExercise.session_id)
        .where(
            WorkoutSet.client_set_id == payload.client_set_id,
            WorkoutSession.user_id == user_id,
        )
        .limit(1)
    )
    if existing_set is not None:
        return LogSetResponse(
            set=_serialize_logged_set(existing_set),
            next_suggestion=build_next_suggestion(
                weight=existing_set.weight,
                reps=existing_set.reps,
                is_failure=existing_set.is_failure,
                is_warmup=existing_set.is_warmup,
            ),
            pr_detected=None,
        )

    workout_exercise_row = db.execute(
        select(WorkoutExercise, WorkoutSession)
        .join(WorkoutSession, WorkoutSession.id == WorkoutExercise.session_id)
        .where(
            WorkoutExercise.id == payload.workout_exercise_id,
            WorkoutSession.user_id == user_id,
        )
        .limit(1)
    ).first()

    if workout_exercise_row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=error_detail(code="NOT_FOUND", message="Workout exercise not found."),
        )

    workout_exercise, session = workout_exercise_row
    if session.status != "active":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_detail(
                code="VALIDATION_ERROR",
                message="Cannot log set for a non-active workout session.",
                field="workout_exercise_id",
            ),
        )

    set_row = WorkoutSet(
        client_set_id=payload.client_set_id,
        workout_exercise_id=payload.workout_exercise_id,
        set_number=payload.set_number,
        weight=payload.weight,
        reps=payload.reps,
        is_failure=payload.is_failure,
        is_warmup=payload.is_warmup,
        rpe=payload.rpe,
        notes=payload.notes,
        client_updated_at=_utc_now_naive(),
        is_synced=False,
    )
    db.add(set_row)

    try:
        db.flush()
    except IntegrityError as error:
        db.rollback()
        duplicate = db.scalar(
            select(WorkoutSet)
            .join(WorkoutExercise, WorkoutExercise.id == WorkoutSet.workout_exercise_id)
            .join(WorkoutSession, WorkoutSession.id == WorkoutExercise.session_id)
            .where(
                WorkoutSet.client_set_id == payload.client_set_id,
                WorkoutSession.user_id == user_id,
            )
            .limit(1)
        )
        if duplicate is not None:
            return LogSetResponse(
                set=_serialize_logged_set(duplicate),
                next_suggestion=build_next_suggestion(
                    weight=duplicate.weight,
                    reps=duplicate.reps,
                    is_failure=duplicate.is_failure,
                    is_warmup=duplicate.is_warmup,
                ),
                pr_detected=None,
            )
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=error_detail(code="CONFLICT", message="Duplicate client_set_id."),
        ) from error

    pr_detected = None
    if workout_exercise.exercise_id is not None:
        pr_detected = detect_and_upsert_pr(
            db=db,
            user_id=user_id,
            exercise_id=workout_exercise.exercise_id,
            weight=payload.weight,
            reps=payload.reps,
            achieved_at=set_row.created_at or _utc_now_naive(),
        )

    db.commit()
    db.refresh(set_row)

    return LogSetResponse(
        set=_serialize_logged_set(set_row),
        next_suggestion=build_next_suggestion(
            weight=set_row.weight,
            reps=set_row.reps,
            is_failure=set_row.is_failure,
            is_warmup=set_row.is_warmup,
        ),
        pr_detected=pr_detected,
    )

