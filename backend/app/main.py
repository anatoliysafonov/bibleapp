from contextlib import asynccontextmanager

from fastapi import FastAPI
from app.services.redis_session import RedisClient
from app.core.database import async_engine

@asynccontextmanager
async def lifespan(app: FastAPI):
    redis_client = RedisClient()
    client_started = redis_client.get_client()
    await client_started.ping()
    app.state.redis = client_started

    yield
    
    await redis_client.close()
    await async_engine.dispose()

from app.api.v1.auth import auth_router

app = FastAPI(lifespan=lifespan)

app.include_router(auth_router)
