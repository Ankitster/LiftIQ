from uuid import UUID

from sqlalchemy.orm import Session

from app.models.workout import WorkoutSession


def enqueue_narrative_generation(db: Session, workout_session_id: UUID) -> None:
    """Stub for async narrative generation queueing."""
    session = db.get(WorkoutSession, workout_session_id)
    if session is None:
        return
    session.ai_narrative = None
