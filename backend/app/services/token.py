from datetime import datetime, timedelta, timezone
from typing import Literal

from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi import Depends, Request, HTTPException, status

import jwt

from app.core.config import settings

ACCESS_SECRET_KEY = settings.access_key
REFRESH_SECRET_KEY = settings.refresh_key
ALGORITHM = "HS256"

def create_access_token(sub : int, session_id: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    payload = {
        "sub": str(sub),
        "type": "access",
        "exp": expire,
        "session_id": session_id,
    }
    return jwt.encode(payload, ACCESS_SECRET_KEY, algorithm=ALGORITHM)

def create_refresh_token(sub:int, session_id: str) ->str:
    expire = datetime.now(timezone.utc) + timedelta(days=7)
    payload = {
            "sub": str(sub),
            "type": "refresh",
            "exp": expire,
            "session_id": session_id,
        }
    return jwt.encode(payload, REFRESH_SECRET_KEY, algorithm=ALGORITHM)


def verify_token(token: str, token_type: Literal["access", "refresh"]) -> tuple[int, str]:
    secret_key = settings.access_key if token_type == "access" else settings.refresh_key
    payload = jwt.decode(
        token,
        secret_key,
        algorithms=[ALGORITHM]
    )
    if payload.get("type") != token_type:
        raise ValueError("Invalid token type")
    payload['token'] = token
    return payload
     
async def get_user_sub_from_jwt(request: Request, credential: HTTPAuthorizationCredentials = Depends(HTTPBearer())):
    token = credential.credentials
    payload = verify_token(token=token, token_type="access")
    signature = token.split(".")[2]
    revoked_signature = await request.app.state.redis.exists(f"{signature}")
    is_token_revoked = True if revoked_signature == 1 else False 
    if is_token_revoked:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Bad credentials"
        )
    return payload