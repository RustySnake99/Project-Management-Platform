from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, UnauthorizedError
from app.core.security import access_token_maker, password_hasher, password_verify
from app.models import RevokedToken, User
from app.schemas.auth import RegisterRequest

def register_user(db: Session, data: RegisterRequest) -> User:
    email = data.email.lower()
    if db.scalar(select(User).where(User.email == email)):
        raise ConflictError("This email is already registered!")
    user = User(email=email, name=data.name, password_hash=password_hasher(data.password))

    db.add(user)
    db.commit()
    db.refresh(user)

    return user
def user_login(db: Session, email: str, password: str) -> str:
    user = db.scalar(select(User).where(User.email == email.lower()))
    if not user or not password_verify(password, user.password_hash):
        raise UnauthorizedError("Invalid Email or Password.....")

    return access_token_maker(user.id)
def user_logout(db: Session, payload: dict) -> None:
    if db.get(RevokedToken, payload["jti"]) is None:
        expires_at = datetime.fromtimestamp(payload["exp"], tz=timezone.utc)
        db.add(RevokedToken(jti=payload["jti"], expires_at=expires_at))
        db.commit()