from uuid import UUID

from fastapi import Depends

from app.core.security import get_current_user_id


def get_authenticated_user_id(user_id: UUID = Depends(get_current_user_id)) -> UUID:
    return user_id

