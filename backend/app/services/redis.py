from app.core.config import settings

import redis.asyncio as redis

class RedisClient():
    def __init__(self):
        self.client = redis.Redis(host=settings.redis_host, port=settings.redis_port, decode_responses=True)

    def get_client(self):
        return self.client

    async def close(self):
        await self.client.aclose()
