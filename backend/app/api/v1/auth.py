from fastapi import APIRouter, Request, Header, status, Depends, Query, HTTPException

from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError
from sqlalchemy import select
from redis.exceptions import RedisError

from pwdlib import PasswordHash
import jwt
from app.core.database import get_async_db
from app.models.models import User

import app.services.security as security

from app.services.token import (
    create_access_token, 
    create_refresh_token, 
    verify_refresh_token, 
    verify_access_token,
    get_user_sub
)
from app.schemas.user import (
    LoginModel,
    TokenResponse,
    UserRegisterModel, 
    UserResponseModel,
    UserShortResponseModel,
    RefreshTokenRequest,
    AccessTokenResponse,
    PasswordChageModel,
)

from app.repositories.user import get_user_by_email, get_user_by_id

from app.core.config import settings

from app.core.redis import redis_start_session, redis_close_session

bearer_scheme = HTTPBearer()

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
async def login(form: LoginModel, request: Request, session: AsyncSession = Depends(get_async_db)) -> TokenResponse:
    user =  await get_user_by_email(email=form.email, session=session)
    if user is None or not security.verify_password(form.password, user.password_hash):
        raise HTTPException (
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Wrong chedentioals"
        )
    access_token = create_access_token(user.id)
    refresh_token = create_refresh_token(user.id)

    await redis_start_session(redis_client = request.app.state.redis, refresh_token=refresh_token)

    return TokenResponse(
        access_token = access_token,
        refresh_token = refresh_token,
        token_type = "bearer"
    )


@auth_router.post("/refresh", response_model=AccessTokenResponse)
async def release_access_token(request: Request, access_token: str = Header(), subtoken: tuple = Depends(get_user_sub), session: AsyncSession = Depends(get_async_db)) -> AccessTokenResponse:
    sub, _ = subtoken
    user = await get_user_by_id(id=sub, session=session)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    new_token = create_access_token(sub=sub)
    await redis_close_session(redis_client=request.app.state.redis, access_token=access_token)
    return AccessTokenResponse(access_token=new_token)


@auth_router.get("/me", response_model=UserShortResponseModel, status_code=status.HTTP_200_OK)
async def get_current_user(
                            subtoken: tuple = Depends(get_user_sub),
                            session: AsyncSession = Depends(get_async_db)
                          ):
    sub, _ = subtoken
    user = await get_user_by_id(id=sub, session=session)
    if user is None or user.is_active is False:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return UserShortResponseModel.model_validate(user)


@auth_router.put("/password-change", status_code=status.HTTP_200_OK)
async def change_password(form: PasswordChageModel, request: Request,
                          subtoken: tuple = Depends(get_user_sub), 

                          session: AsyncSession = Depends(get_async_db)):
    sub, token = subtoken
    user = await get_user_by_id(id=sub, session=session)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    if security.verify_password(plain=form.new_password, hashed=user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="New password must be different that current password"
        )
    user.password_hash = security.password_hashed(password=form.new_password)
    try:
        session.add(user)
        await session.commit()
        await session.refresh(user)
    except IntegrityError:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="..."
        )
    await redis_close_session(redis_client=request.app.state.redis, access_token=token)
    return {"message": "password has been changed"}


@auth_router.get("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(request: Request, credential: HTTPAuthorizationCredentials = Depends(bearer_scheme), 
                          session: AsyncSession = Depends(get_async_db)):
    token = credential.credentials
    await redis_close_session(redis_client=request.app.state.redis, access_token=token)
