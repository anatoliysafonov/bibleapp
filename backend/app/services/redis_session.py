import redis.asyncio as redis
from redis.asyncio import Redis
from redis.exceptions import RedisError
import jwt

from fastapi import HTTPException, status
from app.core.config import settings


class RedisClient():
    def __init__(self):
        self.client = redis.Redis(host=settings.redis_host, port=settings.redis_port, decode_responses=True)

    def get_client(self):
        return self.client

    async def close(self):
        await self.client.aclose()



async def redis_close_jwt_session(redis_client: Redis, access_token: str) -> None:
    payload = jwt.decode(
            access_token,
            settings.access_key,
            algorithms=["HS256"]
        )
    session_id = payload["session_id"]
    signature = access_token.split(".")[2]
    try:
        await redis_client.set(
            signature,
           f"{session_id}",
            ex = 15 * 60
        )
    except RedisError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Redis is not ready"
        )