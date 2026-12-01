from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.exceptions import UnauthorizedError
from app.core.security import decode_access_token
from app.db.session import get_database
from app.models import RevokedToken, User

bearer_scheme = HTTPBearer(auto_error=False)

def get_token_payload(credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme), db: Session = Depends(get_database)) -> dict:
    if credentials is None:
        raise UnauthorizedError("Not authenticated ~ Empty credentials provided!")
    payload = decode_access_token(credentials.credentials)
    if payload is None:
        raise UnauthorizedError("Not authenticated ~ Invalid or expired access token!")
    if db.get(RevokedToken, payload["jti"]):
        raise UnauthorizedError("Not authenticated ~ This token has already been revoked!")
    return payload
def get_current_user(payload: dict = Depends(get_token_payload), db: Session = Depends(get_database)) -> User:
    user = db.get(User, int(payload["sub"]))
    if user is None:
        raise UnauthorizedError("User Error ~ This user no longer exists!")
    return user