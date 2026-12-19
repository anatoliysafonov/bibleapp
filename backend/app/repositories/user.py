from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from fastapi import Depends, HTTPException, status

from sqlalchemy.exc import SQLAlchemyError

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

async def increment_token_version(session: AsyncSession, user: User) -> int:
    try:
        user.token_version += 1
        await session.commit()
    except SQLAlchemyError:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database operation failed"
        )
    return user.token_version
