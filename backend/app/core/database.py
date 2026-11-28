from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy import URL

DATABASEURL = URL.create(
    drivername="postgresql+asyncpg",
    host="aws-0-eu-west-1.pooler.supabase.com",
    password="Volopas.731",
    port=5432,
    database="postgres",
    username="postgres.ovaayqbknadxmleykeva",
)

async_engine = create_async_engine(DATABASEURL, echo=False)

AsyncLocalSession = async_sessionmaker(bind=async_engine)

async def get_async_db():
    async with AsyncLocalSession() as connection:
        yield connection
