from contextlib import asynccontextmanager

from fastapi import FastAPI,HTTPException, status
from redis.exceptions import RedisError

from app.services.redis_session import RedisClient
from app.core.database import async_engine

from app.core.limiter import limiter

from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

@asynccontextmanager
async def lifespan(app: FastAPI):
    redis_client = RedisClient()
    client_started = redis_client.get_client()
    try:
        try:
            await client_started.ping()
            app.state.redis = client_started
        except RedisError:
            raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail="Redis is not ready",
            )
        yield
    finally:
        await redis_client.close()
        await async_engine.dispose()

from app.api.v1.auth import auth_router

app = FastAPI(lifespan=lifespan)
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.state.limiter = limiter

app.include_router(auth_router)
