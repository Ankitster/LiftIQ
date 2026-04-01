from uuid import UUID

from fastapi import Depends

from app.core.security import error_detail, get_current_user_id
from app.dependencies.auth import get_authenticated_user_id
from app.dependencies.db import get_db


def get_current_user(user_id: UUID = Depends(get_current_user_id)) -> dict[str, UUID]:
    return {"user_id": user_id, "sub": user_id}


__all__ = [
    "error_detail",
    "get_authenticated_user_id",
    "get_current_user",
    "get_current_user_id",
    "get_db",
]
