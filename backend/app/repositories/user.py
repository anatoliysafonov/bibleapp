import asyncio

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from fastapi import Depends

from app.models.models import User
from app.core.database import get_async_db


async def get_user_by_email(email: str, session: AsyncSession) -> User | None:
    stmt = select(User).where(User.email == email)
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()
    return user

async def get_user_by_id(id: int, session: AsyncSession) -> User | None:
    stmt = select(User).where(User.id == id)
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()
    return user