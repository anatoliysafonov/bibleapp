from fastapi import APIRouter, status, Depends, Query, HTTPException

from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError
from sqlalchemy import select

from pwdlib import PasswordHash
import jwt

from app.core.database import get_async_db
from app.models.models import User

import app.services.security as security

from app.services.create_tokens import (
    create_access_token, 
    create_refresh_token, 
    verify_refresh_token, 
    verify_access_token,
)
from app.schemas.user import (
    LoginModel,
    TokenResponse,
    UserRegisterModel, 
    UserResponseModel,
    UserShortResponseModel,
    RefreshTokenRequest,
    AccessTokenResponse,
)

from app.repositories.user import get_user_by_email, get_user_by_id

from app.core.config import settings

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


@auth_router.get("/refresh", response_model=AccessTokenResponse)
async def release_access_token(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme), session: AsyncSession = Depends(get_async_db)) -> AccessTokenResponse:
    try:

        token = credentials.credentials
        sub = verify_refresh_token(token=token)
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token is not valid"
        )

    user = await get_user_by_id(id=sub, session=session)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    new_token = create_access_token(sub=sub)
    return AccessTokenResponse(access_token=new_token)


@auth_router.get("/me", response_model=UserShortResponseModel, status_code=status.HTTP_200_OK)
async def get_current_user(
                            credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme), 
                            session: AsyncSession = Depends(get_async_db)
                          ):
    token = credentials.credentials
    sub = verify_access_token(token)
    user = await get_user_by_id(id=sub, session=session)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return UserShortResponseModel.model_validate(user)