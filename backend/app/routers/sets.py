from datetime import UTC, datetime
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.dependencies import error_detail, get_current_user, get_db
from app.models.personal_record import PersonalRecord
from app.models.workout import WorkoutExercise, WorkoutSession, WorkoutSet
from app.schemas.workout import LoggedSet, LogSetRequest, LogSetResponse, PRResponse

router = APIRouter(prefix="/api/v1/sets", tags=["Sets"])


@router.post("", response_model=LogSetResponse, status_code=status.HTTP_201_CREATED)
def log_set(
    payload: LogSetRequest,
    current_user: dict[str, UUID] = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> LogSetResponse:
    user_id = current_user["sub"]

    session = db.get(WorkoutSession, payload.session_id)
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
                message="Cannot log a set for a non-active session.",
                field="session_id",
            ),
        )

    try:
        workout_exercise = db.scalar(
            select(WorkoutExercise)
            .where(
                WorkoutExercise.session_id == payload.session_id,
                WorkoutExercise.exercise_id == payload.exercise_id,
            )
            .limit(1)
        )

        if workout_exercise is None:
            max_order = db.scalar(
                select(func.max(WorkoutExercise.order_index)).where(
                    WorkoutExercise.session_id == payload.session_id
                )
            )
            next_order_index = int(max_order or 0) + 1
            workout_exercise = WorkoutExercise(
                session_id=payload.session_id,
                exercise_id=payload.exercise_id,
                order_index=next_order_index,
                is_substituted=False,
            )
            db.add(workout_exercise)
            db.flush()

        set_count = db.scalar(
            select(func.count(WorkoutSet.id)).where(
                WorkoutSet.workout_exercise_id == workout_exercise.id
            )
        )
        set_number = int(set_count or 0) + 1

        workout_set = WorkoutSet(
            workout_exercise_id=workout_exercise.id,
            set_number=set_number,
            weight=payload.weight,
            reps=payload.reps,
            is_failure=payload.is_failure,
            is_warmup=False,
            rpe=payload.rpe,
            notes=payload.notes,
        )
        db.add(workout_set)
        db.flush()

        volume_increment = payload.weight * payload.reps
        session.total_sets = int(session.total_sets or 0) + 1
        session.total_volume = float(session.total_volume or 0) + float(volume_increment)

        achieved_at = datetime.now(UTC).replace(tzinfo=None)
        estimated_1rm_value = payload.weight * (1 + (payload.reps / 30))

        new_estimated_pr = False
        estimated_record = db.scalar(
            select(PersonalRecord)
            .where(
                PersonalRecord.user_id == user_id,
                PersonalRecord.exercise_id == payload.exercise_id,
                PersonalRecord.type == "estimated_1rm",
                PersonalRecord.reps.is_(None),
            )
            .limit(1)
        )
        if estimated_record is None:
            estimated_record = PersonalRecord(
                user_id=user_id,
                exercise_id=payload.exercise_id,
                type="estimated_1rm",
                value=estimated_1rm_value,
                reps=None,
                achieved_at=achieved_at,
            )
            db.add(estimated_record)
            new_estimated_pr = True
        elif estimated_record.value is None or estimated_1rm_value > estimated_record.value:
            estimated_record.value = estimated_1rm_value
            estimated_record.achieved_at = achieved_at
            new_estimated_pr = True

        new_rep_pr = False
        rep_record = db.scalar(
            select(PersonalRecord)
            .where(
                PersonalRecord.user_id == user_id,
                PersonalRecord.exercise_id == payload.exercise_id,
                PersonalRecord.type == "rep_pr",
                PersonalRecord.reps == payload.reps,
            )
            .limit(1)
        )
        if rep_record is None:
            rep_record = PersonalRecord(
                user_id=user_id,
                exercise_id=payload.exercise_id,
                type="rep_pr",
                value=payload.weight,
                reps=payload.reps,
                achieved_at=achieved_at,
            )
            db.add(rep_record)
            new_rep_pr = True
        elif rep_record.value is None or payload.weight > rep_record.value:
            rep_record.value = payload.weight
            rep_record.achieved_at = achieved_at
            new_rep_pr = True

        db.commit()
        db.refresh(workout_set)
    except SQLAlchemyError as error:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_detail(code="INTERNAL_ERROR", message=f"Failed to log set: {error}"),
        ) from error

    pr_type: str | None = None
    pr_value: float | None = None
    is_new_pr = False

    if new_estimated_pr:
        pr_type = "estimated_1rm"
        pr_value = round(estimated_1rm_value, 2)
        is_new_pr = True
    elif new_rep_pr:
        pr_type = "rep_pr"
        pr_value = payload.weight
        is_new_pr = True

    return LogSetResponse(
        set=LoggedSet(
            id=workout_set.id,
            weight=payload.weight,
            reps=payload.reps,
            set_number=set_number,
        ),
        pr=PRResponse(
            is_new_pr=is_new_pr,
            type=pr_type,
            value=pr_value,
        ),
    )
