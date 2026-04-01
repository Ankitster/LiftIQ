from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, aliased

from app.core.security import error_detail
from app.models.exercise import Exercise
from app.models.template import Template, TemplateExercise
from app.models.workout import WorkoutExercise, WorkoutSession, WorkoutSet
from app.schemas.workout import (
    ActiveWorkoutResponse,
    FinishWorkoutRequest,
    FinishWorkoutResponse,
    LastPerformanceSet,
    LastPerformanceSummary,
    StartWorkoutExercise,
    StartWorkoutRequest,
    StartWorkoutResponse,
    WorkoutSummaryExercise,
    WorkoutSummaryResponse,
    WorkoutSummarySet,
)
from app.services.ai_service import enqueue_narrative_generation


def _utc_now_naive() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


def _get_last_performance(
    db: Session,
    user_id: UUID,
    exercise_id: UUID,
) -> LastPerformanceSummary | None:
    latest_session_row = db.execute(
        select(WorkoutSession.id, WorkoutSession.started_at)
        .join(WorkoutExercise, WorkoutExercise.session_id == WorkoutSession.id)
        .join(WorkoutSet, WorkoutSet.workout_exercise_id == WorkoutExercise.id)
        .where(
            WorkoutSession.user_id == user_id,
            WorkoutSession.status == "completed",
            WorkoutExercise.exercise_id == exercise_id,
        )
        .order_by(WorkoutSession.started_at.desc(), WorkoutSession.created_at.desc())
        .limit(1)
    ).first()

    if latest_session_row is None or latest_session_row.started_at is None:
        return None

    set_rows = db.scalars(
        select(WorkoutSet)
        .join(WorkoutExercise, WorkoutExercise.id == WorkoutSet.workout_exercise_id)
        .where(
            WorkoutExercise.session_id == latest_session_row.id,
            WorkoutExercise.exercise_id == exercise_id,
        )
        .order_by(WorkoutSet.set_number.asc(), WorkoutSet.created_at.asc())
    ).all()

    return LastPerformanceSummary(
        session_date=latest_session_row.started_at.date(),
        sets=[LastPerformanceSet(weight=row.weight, reps=row.reps) for row in set_rows],
    )


def _build_start_exercises_for_session(
    db: Session,
    user_id: UUID,
    session_id: UUID,
) -> list[StartWorkoutExercise]:
    exercise_rows = db.execute(
        select(WorkoutExercise, Exercise)
        .join(Exercise, Exercise.id == WorkoutExercise.exercise_id, isouter=True)
        .where(WorkoutExercise.session_id == session_id)
        .order_by(WorkoutExercise.order_index.asc(), WorkoutExercise.created_at.asc())
    ).all()

    response_items: list[StartWorkoutExercise] = []
    for workout_exercise, exercise in exercise_rows:
        if exercise is None or workout_exercise.exercise_id is None:
            continue
        response_items.append(
            StartWorkoutExercise(
                workout_exercise_id=workout_exercise.id,
                exercise_id=workout_exercise.exercise_id,
                canonical_name=exercise.canonical_name,
                order_index=workout_exercise.order_index,
                default_sets=None,
                rest_seconds=None,
                last_performance=_get_last_performance(db, user_id, workout_exercise.exercise_id),
            )
        )

    return response_items


def start_workout(
    db: Session,
    user_id: UUID,
    payload: StartWorkoutRequest,
) -> StartWorkoutResponse:
    active_session = db.scalar(
        select(WorkoutSession)
        .where(WorkoutSession.user_id == user_id, WorkoutSession.status == "active")
        .order_by(WorkoutSession.started_at.desc(), WorkoutSession.created_at.desc())
        .limit(1)
    )
    if active_session is not None:
        return StartWorkoutResponse(
            session_id=active_session.id,
            name=active_session.name,
            started_at=active_session.started_at,
            exercises=_build_start_exercises_for_session(db, user_id, active_session.id),
        )

    template: Template | None = None
    if payload.template_id is not None:
        template = db.scalar(
            select(Template).where(Template.id == payload.template_id, Template.user_id == user_id).limit(1)
        )
        if template is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=error_detail(code="NOT_FOUND", message="Template not found."),
            )

    session = WorkoutSession(
        user_id=user_id,
        name=template.name if template is not None else None,
        started_at=_utc_now_naive(),
        status="active",
        total_volume=0.0,
        total_sets=0,
        is_deload=False,
    )
    db.add(session)
    db.flush()

    response_exercises: list[StartWorkoutExercise] = []
    if template is not None:
        template_rows = db.execute(
            select(TemplateExercise, Exercise)
            .join(Exercise, Exercise.id == TemplateExercise.exercise_id)
            .where(TemplateExercise.template_id == template.id)
            .order_by(TemplateExercise.order_index.asc(), TemplateExercise.id.asc())
        ).all()

        for template_exercise, exercise in template_rows:
            if template_exercise.exercise_id is None:
                continue

            workout_exercise = WorkoutExercise(
                session_id=session.id,
                exercise_id=template_exercise.exercise_id,
                order_index=template_exercise.order_index,
                is_substituted=False,
                original_exercise_id=None,
            )
            db.add(workout_exercise)
            db.flush()

            response_exercises.append(
                StartWorkoutExercise(
                    workout_exercise_id=workout_exercise.id,
                    exercise_id=template_exercise.exercise_id,
                    canonical_name=exercise.canonical_name,
                    order_index=template_exercise.order_index,
                    default_sets=template_exercise.default_sets,
                    rest_seconds=template_exercise.rest_seconds,
                    last_performance=_get_last_performance(db, user_id, template_exercise.exercise_id),
                )
            )

    db.commit()

    return StartWorkoutResponse(
        session_id=session.id,
        name=session.name,
        started_at=session.started_at,
        exercises=response_exercises,
    )


def get_active_workout(db: Session, user_id: UUID) -> ActiveWorkoutResponse | None:
    active_session = db.scalar(
        select(WorkoutSession)
        .where(WorkoutSession.user_id == user_id, WorkoutSession.status == "active")
        .order_by(WorkoutSession.started_at.desc(), WorkoutSession.created_at.desc())
        .limit(1)
    )
    if active_session is None:
        return None

    exercise_count = db.scalar(
        select(func.count(WorkoutExercise.id)).where(WorkoutExercise.session_id == active_session.id)
    )
    set_count = db.scalar(
        select(func.count(WorkoutSet.id))
        .join(WorkoutExercise, WorkoutExercise.id == WorkoutSet.workout_exercise_id)
        .where(WorkoutExercise.session_id == active_session.id)
    )

    elapsed_minutes = 0
    if active_session.started_at is not None:
        elapsed_minutes = max(
            0,
            int((_utc_now_naive() - active_session.started_at).total_seconds() // 60),
        )

    return ActiveWorkoutResponse(
        session_id=active_session.id,
        name=active_session.name,
        started_at=active_session.started_at,
        status=active_session.status or "active",
        exercise_count=int(exercise_count or 0),
        set_count=int(set_count or 0),
        elapsed_minutes=elapsed_minutes,
    )


def finish_workout(
    db: Session,
    user_id: UUID,
    workout_id: UUID,
    payload: FinishWorkoutRequest,
) -> FinishWorkoutResponse:
    session = db.scalar(
        select(WorkoutSession).where(WorkoutSession.id == workout_id, WorkoutSession.user_id == user_id).limit(1)
    )
    if session is None:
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
                field="id",
            ),
        )

    aggregate_row = db.execute(
        select(
            func.coalesce(func.count(WorkoutSet.id), 0),
            func.coalesce(func.sum(WorkoutSet.weight * func.coalesce(WorkoutSet.reps, 0)), 0.0),
        )
        .select_from(WorkoutExercise)
        .join(WorkoutSet, WorkoutSet.workout_exercise_id == WorkoutExercise.id, isouter=True)
        .where(WorkoutExercise.session_id == session.id)
    ).one()

    total_sets = int(aggregate_row[0] or 0)
    total_volume = float(aggregate_row[1] or 0.0)
    ended_at = payload.ended_at.replace(tzinfo=None) if payload.ended_at is not None else _utc_now_naive()

    session.status = "completed"
    session.ended_at = ended_at
    session.total_sets = total_sets
    session.total_volume = total_volume
    if payload.stimulus_rating is not None:
        session.stimulus_rating = payload.stimulus_rating

    enqueue_narrative_generation(db, session.id)
    db.commit()

    duration_minutes = 0
    if session.started_at is not None and session.ended_at is not None:
        duration_minutes = max(0, int((session.ended_at - session.started_at).total_seconds() // 60))

    return FinishWorkoutResponse(
        session_id=session.id,
        total_volume=total_volume,
        total_sets=total_sets,
        duration_minutes=duration_minutes,
        narrative_status="generating",
    )


def get_workout_summary(db: Session, user_id: UUID, workout_id: UUID) -> WorkoutSummaryResponse:
    session = db.scalar(
        select(WorkoutSession).where(WorkoutSession.id == workout_id, WorkoutSession.user_id == user_id).limit(1)
    )
    if session is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=error_detail(code="NOT_FOUND", message="Workout session not found."),
        )

    exercise_alias = aliased(Exercise)
    exercise_rows = db.execute(
        select(WorkoutExercise, exercise_alias.canonical_name)
        .join(exercise_alias, exercise_alias.id == WorkoutExercise.exercise_id, isouter=True)
        .where(WorkoutExercise.session_id == workout_id)
        .order_by(WorkoutExercise.order_index.asc(), WorkoutExercise.created_at.asc())
    ).all()

    set_rows = db.scalars(
        select(WorkoutSet)
        .join(WorkoutExercise, WorkoutExercise.id == WorkoutSet.workout_exercise_id)
        .where(WorkoutExercise.session_id == workout_id)
        .order_by(WorkoutExercise.order_index.asc(), WorkoutSet.set_number.asc(), WorkoutSet.created_at.asc())
    ).all()

    sets_by_workout_exercise: dict[UUID, list[WorkoutSummarySet]] = {}
    for set_row in set_rows:
        if set_row.workout_exercise_id is None:
            continue
        sets_by_workout_exercise.setdefault(set_row.workout_exercise_id, []).append(
            WorkoutSummarySet(
                id=set_row.id,
                set_number=set_row.set_number,
                weight=set_row.weight,
                reps=set_row.reps,
                rpe=set_row.rpe,
                is_failure=set_row.is_failure,
                is_warmup=set_row.is_warmup,
            )
        )

    exercises: list[WorkoutSummaryExercise] = []
    for workout_exercise, canonical_name in exercise_rows:
        exercises.append(
            WorkoutSummaryExercise(
                workout_exercise_id=workout_exercise.id,
                exercise_id=workout_exercise.exercise_id,
                canonical_name=canonical_name,
                order_index=workout_exercise.order_index,
                is_substituted=workout_exercise.is_substituted,
                sets=sets_by_workout_exercise.get(workout_exercise.id, []),
            )
        )

    return WorkoutSummaryResponse(
        id=session.id,
        name=session.name,
        started_at=session.started_at,
        ended_at=session.ended_at,
        status=session.status,
        stimulus_rating=session.stimulus_rating,
        total_volume=session.total_volume,
        total_sets=session.total_sets,
        ai_narrative=session.ai_narrative,
        exercises=exercises,
    )

