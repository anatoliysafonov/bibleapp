from fastapi import APIRouter, status, Depends, Query, HTTPException

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError
from sqlalchemy import select

from pwdlib import PasswordHash

from app.core.database import get_async_db
from app.models.models import User

import app.services.security as security
from app.services.create_tokens import create_access_token, create_refresh_token
from app.schemas.user import UserRegisterModel, UserResponseModel, LoginModel, TokenResponse
from app.repositories.user import get_user_by_email

from app.core.config import settings

auth_router = APIRouter(prefix="/auth", tags=["AUTH"])


@auth_router.post("/register", status_code=status.HTTP_201_CREATED)
async def user_register(form: UserRegisterModel, session = Depends(get_async_db)) ->  UserResponseModel:
    user = await get_user_by_email(email=form.email, session=session)
    if user is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User already exists"
        )        
    user: User =  User (
        email = form.email,
        password_hash = security.password_hashed(form.password)
    )
    try:
        session.add(user)
        await session.commit()
        await session.refresh(user)
        return UserResponseModel.model_validate(user)
    except IntegrityError:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already exixsted"
        )

@auth_router.post("/login", status_code=status.HTTP_200_OK)
async def login(form: LoginModel, session: AsyncSession = Depends(get_async_db)) -> TokenResponse:
    user =  await get_user_by_email(email=form.email, session=session)
    if user is None or not security.verify_password(form.password, user.password_hash):
        raise HTTPException (
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Wrong chedentioals"
        )
    access_token = create_access_token(user.id)
    refresh_token = create_refresh_token(user.id)

    return TokenResponse(
        access_token = access_token,
        refresh_token = refresh_token,
        token_type = "bearer"
    )