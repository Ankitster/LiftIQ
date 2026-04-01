from __future__ import annotations

from datetime import datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.personal_record import PersonalRecord
from app.schemas.workout import PRDetected


def _build_delta_percent(current: float, previous: float | None) -> float | None:
    if previous is None or previous == 0:
        return None
    return round(((current - previous) / previous) * 100, 2)


def detect_and_upsert_pr(
    db: Session,
    user_id: UUID,
    exercise_id: UUID,
    weight: float,
    reps: int | None,
    achieved_at: datetime,
) -> PRDetected | None:
    best_pr: PRDetected | None = None

    if reps is not None:
        estimated_1rm_value = weight * (1 + (reps / 30))
        estimated_record = db.scalar(
            select(PersonalRecord)
            .where(
                PersonalRecord.user_id == user_id,
                PersonalRecord.exercise_id == exercise_id,
                PersonalRecord.type == "estimated_1rm",
                PersonalRecord.reps.is_(None),
            )
            .limit(1)
        )

        previous_1rm = estimated_record.value if estimated_record is not None else None
        if estimated_record is None:
            db.add(
                PersonalRecord(
                    user_id=user_id,
                    exercise_id=exercise_id,
                    type="estimated_1rm",
                    value=estimated_1rm_value,
                    reps=None,
                    achieved_at=achieved_at,
                )
            )
            best_pr = PRDetected(
                type="estimated_1rm",
                value=round(estimated_1rm_value, 2),
                previous_value=previous_1rm,
                delta_percent=_build_delta_percent(estimated_1rm_value, previous_1rm),
            )
        elif previous_1rm is None or estimated_1rm_value > previous_1rm:
            estimated_record.value = estimated_1rm_value
            estimated_record.achieved_at = achieved_at
            best_pr = PRDetected(
                type="estimated_1rm",
                value=round(estimated_1rm_value, 2),
                previous_value=previous_1rm,
                delta_percent=_build_delta_percent(estimated_1rm_value, previous_1rm),
            )

    if reps is not None:
        rep_record = db.scalar(
            select(PersonalRecord)
            .where(
                PersonalRecord.user_id == user_id,
                PersonalRecord.exercise_id == exercise_id,
                PersonalRecord.type == "rep_pr",
                PersonalRecord.reps == reps,
            )
            .limit(1)
        )

        previous_value = rep_record.value if rep_record is not None else None
        if rep_record is None:
            db.add(
                PersonalRecord(
                    user_id=user_id,
                    exercise_id=exercise_id,
                    type="rep_pr",
                    value=weight,
                    reps=reps,
                    achieved_at=achieved_at,
                )
            )
            if best_pr is None:
                best_pr = PRDetected(
                    type="rep_pr",
                    value=weight,
                    previous_value=previous_value,
                    delta_percent=_build_delta_percent(weight, previous_value),
                )
        elif previous_value is None or weight > previous_value:
            rep_record.value = weight
            rep_record.achieved_at = achieved_at
            if best_pr is None:
                best_pr = PRDetected(
                    type="rep_pr",
                    value=weight,
                    previous_value=previous_value,
                    delta_percent=_build_delta_percent(weight, previous_value),
                )

    return best_pr
