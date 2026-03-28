from collections.abc import Generator
import os
from pathlib import Path
from uuid import UUID

from dotenv import load_dotenv
from fastapi import HTTPException, Request, status
from jose import JWTError, jwt
from jose.exceptions import ExpiredSignatureError
from sqlalchemy.orm import Session

from app.db.session import SessionLocal

backend_dir = Path(__file__).resolve().parents[1]
load_dotenv(backend_dir / ".env")


def error_detail(code: str, message: str, field: str | None = None) -> dict[str, dict[str, str]]:
    payload: dict[str, str] = {
        "code": code,
        "message": message,
    }
    if field is not None:
        payload["field"] = field
    return {"error": payload}


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_token_from_header(request: Request) -> str:
    auth_header = request.headers.get("Authorization")
    if not auth_header:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=error_detail(code="UNAUTHORIZED", message="Missing Authorization header."),
        )

    scheme, _, token = auth_header.partition(" ")
    if scheme.lower() != "bearer" or not token.strip():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=error_detail(code="UNAUTHORIZED", message="Invalid Authorization header format."),
        )

    return token.strip()


def get_current_user(request: Request) -> dict[str, UUID]:
    token = get_token_from_header(request)

    jwt_secret = os.getenv("SUPABASE_JWT_SECRET")
    if not jwt_secret:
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
            jwt_secret,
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
    if not isinstance(subject, str):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=error_detail(code="UNAUTHORIZED", message="Token is missing subject."),
        )

    try:
        user_id = UUID(subject)
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=error_detail(code="UNAUTHORIZED", message="Token subject is not a valid UUID."),
        ) from error

    return {"user_id": user_id, "sub": user_id}
