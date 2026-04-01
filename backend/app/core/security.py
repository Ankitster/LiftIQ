from __future__ import annotations

from typing import Any
from uuid import UUID

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from jose.exceptions import ExpiredSignatureError

from app.core.config import settings

bearer_scheme = HTTPBearer(auto_error=False)


def error_detail(code: str, message: str, field: str | None = None) -> dict[str, dict[str, str]]:
    payload: dict[str, str] = {"code": code, "message": message}
    if field is not None:
        payload["field"] = field
    return {"error": payload}


def verify_jwt_token(token: str) -> dict[str, Any]:
    if not settings.supabase_jwt_secret:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_detail(
                code="INTERNAL_ERROR",
                message="SUPABASE_JWT_SECRET is not configured.",
            ),
        )

    try:
        payload = jwt.decode(
            token,
            settings.supabase_jwt_secret,
            algorithms=["HS256"],
            options={"verify_aud": False},
        )
    except ExpiredSignatureError as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=error_detail(code="UNAUTHORIZED", message="Token has expired."),
        ) from error
    except JWTError as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=error_detail(code="UNAUTHORIZED", message="Invalid token."),
        ) from error

    subject = payload.get("sub")
    if not isinstance(subject, str) or not subject.strip():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=error_detail(code="UNAUTHORIZED", message="Token subject is missing."),
        )

    try:
        UUID(subject)
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=error_detail(code="UNAUTHORIZED", message="Token subject is not a valid UUID."),
        ) from error

    return payload


def get_current_user_id(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> UUID:
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=error_detail(code="UNAUTHORIZED", message="Missing Authorization header."),
        )

    token = credentials.credentials.strip()
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=error_detail(code="UNAUTHORIZED", message="Invalid Authorization header format."),
        )

    payload = verify_jwt_token(token)
    subject = payload["sub"]
    return UUID(subject)

