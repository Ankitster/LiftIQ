from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.security import get_current_user_id
from app.dependencies.db import get_db
from app.schemas.workout import LogSetRequest, LogSetResponse
from app.services.set_service import log_set

router = APIRouter(prefix="/api/v1/sets", tags=["Sets"])


@router.post("", response_model=LogSetResponse, status_code=status.HTTP_201_CREATED)
def log_set_endpoint(
    payload: LogSetRequest,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
) -> LogSetResponse:
    return log_set(db=db, user_id=user_id, payload=payload)

