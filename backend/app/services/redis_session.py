import time

import redis.asyncio as redis
from fastapi import HTTPException, status
from redis.asyncio import Redis
from redis.exceptions import RedisError

from app.core.config import settings
from app.services.token import TokenType, verify_token


class RedisClient:
    def __init__(self):
        self.client = redis.Redis(
            host=settings.redis_host,
            port=settings.redis_port,
            decode_responses=True,
        )

    def get_client(self) -> Redis:
        return self.client

    async def close(self) -> None:
        await self.client.aclose()


async def redis_close_jwt_session(
    redis_client: Redis,
    token: str,
    token_type: TokenType = "access",
) -> bool | None:
    """True: сесію щойно закрито. None: вона вже була закрита."""
    payload = verify_token(token, token_type)
    ttl = payload["session_exp"] - int(time.time())

    try:
        return await redis_client.set(payload["session_id"], 1, ex=ttl, nx=True)
    except RedisError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Redis is not ready",
        )