from datetime import datetime, timedelta, timezone

from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi import Depends, Request, HTTPException, status

import jwt

from app.core.config import settings

ACCESS_SECRET_KEY = settings.access_key
REFRESH_SECRET_KEY = settings.refresh_key
ALGORITHM = "HS256"

def create_access_token(sub : int, nonce: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    payload = {
        "sub": str(sub),
        "type": "access",
        "exp": expire,
        "nonce": nonce,
    }
    return jwt.encode(payload, ACCESS_SECRET_KEY, algorithm=ALGORITHM)

def create_refresh_token(sub:int, nonce: str) ->str:
    expire = datetime.now(timezone.utc) + timedelta(days=7)
    payload = {
            "sub": str(sub),
            "type": "refresh",
            "exp": expire,
            "nonce": nonce,
        }
    return jwt.encode(payload, REFRESH_SECRET_KEY, algorithm=ALGORITHM)


def verify_refresh_token(token: str) -> tuple[int, str]:
    payload = jwt.decode(
        token,
        REFRESH_SECRET_KEY,
        algorithms=[ALGORITHM]
    )
    if payload.get("type") != "refresh":
        raise ValueError("Invalid token type")

    return int(payload['sub']), payload["nonce"]

def verify_access_token(token: str) -> tuple[int, str]:
    payload = jwt.decode(
        token,
        ACCESS_SECRET_KEY,
        algorithms=[ALGORITHM]
    )
    if payload.get("type") != "access":
        raise ValueError("Invalid token type")

    return int(payload['sub']), payload["nonce"]


     
async def get_user_sub_from_jwt(request: Request, credential: HTTPAuthorizationCredentials = Depends(HTTPBearer())):
    token = credential.credentials
    sub, nonce = verify_access_token(token=token)
    revoked_signature = await request.app.state.redis.get(f"revoke:{nonce}")
    is_token_revoked = True if revoked_signature == token.split(".")[2] else False 
    if is_token_revoked:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Bad credentials"
        )
    return sub, token, nonce