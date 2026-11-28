from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy import URL

from app.core.config import settings

DATABASEURL = URL.create(
    drivername = settings.drivername,
    host = settings.host,
    password = settings.password,
    port = settings.port,
    database = settings.database,
    username = settings.username,
)

async_engine = create_async_engine(DATABASEURL, echo=False)

AsyncLocalSession = async_sessionmaker(bind=async_engine)

async def get_async_db():
    async with AsyncLocalSession() as connection:
        yield connection
