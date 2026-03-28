from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session, aliased

from app.dependencies import get_current_user, get_db
from app.models.exercise import Exercise, ExerciseFormCue as ExerciseFormCueModel
from app.models.exercise import ExerciseSubstitution as ExerciseSubstitutionModel
from app.models.personal_record import PersonalRecord
from app.models.workout import WorkoutExercise, WorkoutSession, WorkoutSet
from app.schemas.exercise import (
    ExerciseDetail,
    ExerciseFormCue,
    ExerciseListItem,
    ExerciseSubstitution,
    LastPerformanceResponse,
    LastPerformanceSet,
    PRValue,
    PersonalRecordsResponse,
    RepPR,
)

router = APIRouter(prefix="/api/v1/exercises", tags=["Exercises"])


@router.get("", response_model=list[ExerciseListItem])
def list_exercises(
    search: str | None = Query(default=None),
    primary_muscle: str | None = Query(default=None),
    category: str | None = Query(default=None),
    limit: int = Query(default=20, ge=1, le=50),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> list[Exercise]:
    statement = select(Exercise)

    normalized_search = search.strip() if search is not None else ""
    if normalized_search:
        pattern = f"%{normalized_search}%"
        statement = statement.where(
            or_(
                Exercise.name.ilike(pattern),
                Exercise.canonical_name.ilike(pattern),
            )
        )

    if primary_muscle is not None and primary_muscle.strip():
        statement = statement.where(Exercise.primary_muscle == primary_muscle.strip())

    if category is not None and category.strip():
        statement = statement.where(Exercise.category == category.strip())

    statement = statement.order_by(Exercise.name.asc()).limit(limit).offset(offset)
    return db.scalars(statement).all()


@router.get("/{exercise_id}/last-performance", response_model=LastPerformanceResponse)
def get_last_performance(
    exercise_id: UUID,
    current_user: dict[str, UUID] = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> LastPerformanceResponse:
    user_id = current_user["sub"]

    latest_session = (
        select(
            WorkoutSession.id.label("session_id"),
            WorkoutSession.started_at.label("last_performed_at"),
        )
        .join(WorkoutExercise, WorkoutExercise.session_id == WorkoutSession.id)
        .join(WorkoutSet, WorkoutSet.workout_exercise_id == WorkoutExercise.id)
        .where(
            WorkoutSession.user_id == user_id,
            WorkoutExercise.exercise_id == exercise_id,
        )
        .order_by(WorkoutSession.started_at.desc())
        .limit(1)
        .subquery()
    )

    set_rows = db.execute(
        select(
            latest_session.c.last_performed_at,
            WorkoutSet.weight,
            WorkoutSet.reps,
            WorkoutSet.is_failure,
            WorkoutSet.rpe,
            WorkoutSet.set_number,
            WorkoutSet.created_at,
        )
        .select_from(latest_session)
        .join(WorkoutExercise, WorkoutExercise.session_id == latest_session.c.session_id)
        .join(WorkoutSet, WorkoutSet.workout_exercise_id == WorkoutExercise.id)
        .where(WorkoutExercise.exercise_id == exercise_id)
        .order_by(WorkoutSet.set_number.asc(), WorkoutSet.created_at.asc())
    ).all()

    if not set_rows:
        return LastPerformanceResponse(
            exercise_id=exercise_id,
            last_performed_at=None,
            sets=[],
        )

    return LastPerformanceResponse(
        exercise_id=exercise_id,
        last_performed_at=set_rows[0].last_performed_at,
        sets=[
            LastPerformanceSet(
                weight=row.weight,
                reps=row.reps,
                is_failure=row.is_failure,
                rpe=row.rpe,
            )
            for row in set_rows
        ],
    )


@router.get("/{exercise_id}/personal-records", response_model=PersonalRecordsResponse)
def get_personal_records(
    exercise_id: UUID,
    current_user: dict[str, UUID] = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PersonalRecordsResponse:
    user_id = current_user["sub"]

    estimated_record = db.scalar(
        select(PersonalRecord)
        .where(
            PersonalRecord.user_id == user_id,
            PersonalRecord.exercise_id == exercise_id,
            PersonalRecord.type == "estimated_1rm",
            PersonalRecord.reps.is_(None),
        )
        .order_by(PersonalRecord.achieved_at.desc())
        .limit(1)
    )

    rep_records = db.scalars(
        select(PersonalRecord)
        .where(
            PersonalRecord.user_id == user_id,
            PersonalRecord.exercise_id == exercise_id,
            PersonalRecord.type == "rep_pr",
            PersonalRecord.reps.is_not(None),
        )
        .order_by(PersonalRecord.reps.asc())
    ).all()

    estimated_1rm = None
    if estimated_record is not None and estimated_record.value is not None:
        estimated_1rm = PRValue(
            value=estimated_record.value,
            achieved_at=estimated_record.achieved_at,
        )

    rep_prs = [
        RepPR(
            reps=record.reps,
            value=record.value,
            achieved_at=record.achieved_at,
        )
        for record in rep_records
        if record.reps is not None and record.value is not None
    ]

    return PersonalRecordsResponse(
        exercise_id=exercise_id,
        estimated_1rm=estimated_1rm,
        rep_prs=rep_prs,
    )


@router.get("/{exercise_id}", response_model=ExerciseDetail)
def get_exercise_detail(exercise_id: UUID, db: Session = Depends(get_db)) -> ExerciseDetail:
    exercise = db.get(Exercise, exercise_id)
    if exercise is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Exercise not found.",
        )

    form_cue_rows = db.scalars(
        select(ExerciseFormCueModel)
        .where(ExerciseFormCueModel.exercise_id == exercise_id)
        .order_by(
            ExerciseFormCueModel.type.asc(),
            ExerciseFormCueModel.order_index.asc(),
            ExerciseFormCueModel.id.asc(),
        )
    ).all()

    substitute_exercise = aliased(Exercise)
    substitution_rows = db.execute(
        select(
            substitute_exercise.id,
            substitute_exercise.canonical_name,
            ExerciseSubstitutionModel.priority,
        )
        .join(
            substitute_exercise,
            ExerciseSubstitutionModel.substitute_exercise_id == substitute_exercise.id,
        )
        .where(ExerciseSubstitutionModel.exercise_id == exercise_id)
        .order_by(
            ExerciseSubstitutionModel.priority.asc(),
            substitute_exercise.name.asc(),
        )
    ).all()

    form_cues = [
        ExerciseFormCue(
            type=row.type,
            content=row.content,
            order_index=row.order_index,
        )
        for row in form_cue_rows
    ]
    substitutions = [
        ExerciseSubstitution(
            id=row.id,
            canonical_name=row.canonical_name,
            priority=row.priority,
        )
        for row in substitution_rows
    ]

    return ExerciseDetail(
        id=exercise.id,
        name=exercise.name,
        canonical_name=exercise.canonical_name,
        primary_muscle=exercise.primary_muscle,
        secondary_muscles=exercise.secondary_muscles,
        category=exercise.category,
        movement_pattern=exercise.movement_pattern,
        typical_rep_min=exercise.typical_rep_min,
        typical_rep_max=exercise.typical_rep_max,
        progression_type=exercise.progression_type,
        weight_increment=exercise.weight_increment,
        fatigue_profile=exercise.fatigue_profile,
        progression_speed=exercise.progression_speed,
        equipment=exercise.equipment,
        form_cues=form_cues,
        substitutions=substitutions,
    )
