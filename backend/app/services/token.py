import time
from secrets import token_hex
from typing import Literal

import jwt
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from redis.asyncio import Redis
from redis.exceptions import RedisError

from app.core.config import settings

TokenType = Literal["access", "refresh"]

ACCESS_TTL = 15 * 60
SESSION_TTL = 7 * 24 * 3600


def unauthorized() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Bad credentials",
    )


def create_token(
    sub: int,
    session_id: str,
    token_type: TokenType,
    token_version: int,
    session_exp: int | None = None,
    token_expire: int | None = None,
) -> str:
    now = int(time.time())
    session_exp = session_exp or now + SESSION_TTL

    if token_expire is None:
        token_expire = now + ACCESS_TTL if token_type == "access" else session_exp

    payload = {
        "sub": str(sub),
        "type": token_type,
        # жоден токен не живе довше за сесію
        "exp": min(token_expire, session_exp),
        "session_exp": session_exp,
        "session_id": session_id,
        "token_version": token_version,
    }

    secret_key = settings.access_key if token_type == "access" else settings.refresh_key
    return jwt.encode(payload, secret_key, algorithm=settings.algorithm)


def create_session(sub: int, token_version: int) -> tuple[str, str]:
    session_id = token_hex(16)
    session_exp = int(time.time()) + SESSION_TTL

    access_token = create_token(sub=sub, session_id=session_id, token_type="access", 
                                session_exp=session_exp, token_version=token_version)
    refresh_token = create_token(sub=sub, session_id=session_id, token_type="refresh", 
                                 session_exp=session_exp, token_version=token_version)

    return access_token, refresh_token


def verify_token(token: str, token_type: TokenType) -> dict:
    secret_key = settings.access_key if token_type == "access" else settings.refresh_key

    try:
        payload = jwt.decode(token, secret_key, algorithms=[settings.algorithm])
    except jwt.InvalidTokenError:
        raise unauthorized()

    if payload.get("type") != token_type or not payload.get("session_id"):
        raise unauthorized()

    return payload


async def is_session_closed(redis_client: Redis, session_id: str) -> None:
    try:
        if await redis_client.exists(session_id):
            raise unauthorized()
    except RedisError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Redis is UNAVAILABLE"
        )


async def get_user_from_jwt(
    request: Request,
    credential: HTTPAuthorizationCredentials = Depends(HTTPBearer()),
) -> dict:
    payload = verify_token(credential.credentials, "access")
    await is_session_closed(request.app.state.redis, payload["session_id"])
    return payload

async def get_user_from_jwt_refresh(
    request: Request,
    credential: HTTPAuthorizationCredentials = Depends(HTTPBearer()),
) -> dict:
    payload = verify_token(credential.credentials, "refresh")
    await is_session_closed(request.app.state.redis, payload["session_id"])
    return payload