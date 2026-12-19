from fastapi import Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.token import get_user_from_jwt
from app.core.database import get_async_db
from app.repositories.user import get_user_by_id
from app.models.models import User

async def get_current_user(payload: dict = Depends(get_user_from_jwt),
                           session: AsyncSession = Depends(get_async_db)
                           ) -> User:
    user = await get_user_by_id(id = int(payload.get('sub')), session = session)
    if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail= "User not found"
            )
    if payload.get('token_version') != user.token_version:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Token"
                )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail= "User is unauthorized"
        )
    return user