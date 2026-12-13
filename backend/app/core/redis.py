from redis.asyncio import Redis
from redis.exceptions import RedisError
import jwt

from fastapi import HTTPException, status
from app.core.config import settings


async def redis_start_session(redis_client: Redis, refresh_token: str) -> None:
    payload = jwt.decode(
        refresh_token,
        settings.refresh_key,
        algorithms=["HS256"]
    )
    sub = payload["sub"]
    signature = refresh_token.split(".")[2]
    try:
        await redis_client.set(
            f"active:{sub}",
            signature,
            ex= 7 * 24 * 60 * 60
        )
    except RedisError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Redis is not ready"
        )

async def redis_close_session(redis_client: Redis, access_token: str) -> None:
    payload = jwt.decode(
            access_token,
            settings.access_key,
            algorithms=["HS256"]
        )
    sub = payload["sub"]
    signature = access_token.split(".")[2]
    try:
        await redis_client.delete(f"active:{sub}")
        await redis_client.set(
           f"revoke:{sub}",
            signature,
            ex = 15 * 60
        )
    except RedisError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Redis is not ready"
        )