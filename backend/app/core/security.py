import uuid
from datetime import datetime, timedelta, timezone
import bcrypt
import jwt
from jwt import PyJWTError

from app.core.config import settings

def password_hasher(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
def password_verify(password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode(), password_hash.encode())
    except ValueError:
        return False
def access_token_maker(user_id: int) -> str:
    now = datetime.now(timezone.utc)
    payload = {"sub": str(user_id), "jti": uuid.uuid4().hex, "timestamp": now, "expiry": now + timedelta(minutes=settings.token_expiry_minutes)}

    return jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)
def decode_access_token(token: str) -> dict | None:
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
    except PyJWTError:
        return None
    if "sub" not in payload or "jti" not in payload:
        return None
    return payload
