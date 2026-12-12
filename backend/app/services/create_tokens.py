from datetime import datetime, timedelta, timezone

import jwt

from app.core.config import settings

ACCESS_SECRET_KEY = settings.access_key
REFRESH_SECRET_KEY = settings.refresh_key
ALGORITHM = "HS256"


def create_access_token(sub : int) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    payload = {
        "sub": str(sub),
        "type": "access",
        "exp": expire,
    }
    return jwt.encode(payload, ACCESS_SECRET_KEY, algorithm=ALGORITHM)

def create_refresh_token(sub:int) ->str:
    expire = datetime.now(timezone.utc) + timedelta(days=7)
    payload = {
            "sub": str(sub),
            "type": "refresh",
            "exp": expire,
        }
    return jwt.encode(payload, REFRESH_SECRET_KEY, algorithm=ALGORITHM)


def verify_refresh_token(token: str) -> int:
    payload = jwt.decode(
        token,
        REFRESH_SECRET_KEY,
        algorithms=[ALGORITHM]
    )
    if payload.get("type") != "refresh":
        raise ValueError("Invalid token type")

    return int(payload["sub"])

def verify_access_token(token: str) -> int:
    payload = jwt.decode(
        token,
        ACCESS_SECRET_KEY,
        algorithms=[ALGORITHM]
    )
    if payload.get("type") != "access":
        raise ValueError("Invalid token type")

    return int(payload["sub"])