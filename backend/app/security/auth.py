from datetime import datetime, timedelta, timezone

from fastapi import Depends, Header, HTTPException
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.infrastructure.db.models import User
from app.infrastructure.db.session import get_db

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    return pwd_context.verify(password, password_hash)


def create_access_token(subject: str, role: str, settings: Settings) -> str:
    expires = datetime.now(timezone.utc) + timedelta(minutes=settings.jwt_exp_minutes)
    payload = {"sub": subject, "role": role, "exp": expires}
    return jwt.encode(payload, settings.jwt_secret.get_secret_value(), algorithm=settings.jwt_algorithm)


def _decode_token(token: str, settings: Settings) -> dict:
    try:
        return jwt.decode(token, settings.jwt_secret.get_secret_value(), algorithms=[settings.jwt_algorithm])
    except JWTError as exc:
        raise HTTPException(status_code=401, detail="Invalid token") from exc


def current_principal(
    authorization: str | None = Header(default=None),
    settings: Settings = Depends(get_settings),
    db: Session = Depends(get_db),
) -> dict:
    if not authorization or not authorization.startswith("Bearer "):
        if settings.mode == "enterprise":
            raise HTTPException(status_code=401, detail="Missing bearer token")
        return {"sub": "local-admin", "role": "admin"}

    payload = _decode_token(authorization.split(" ", 1)[1], settings)
    subject = payload.get("sub")
    role = payload.get("role", "viewer")
    if not subject:
        raise HTTPException(status_code=401, detail="Token subject missing")

    user = db.scalars(select(User).where(User.username == subject)).first()
    if not user or not user.is_active:
        raise HTTPException(status_code=401, detail="User not active")
    return {"sub": subject, "role": role, "tenant_id": user.tenant_id}
