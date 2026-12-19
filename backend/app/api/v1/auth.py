from secrets import token_hex

import jwt

from fastapi import APIRouter, Depends, HTTPException, Request, Response,status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_async_db
from app.models.models import User
from app.repositories.user import get_user_by_email, get_user_by_id, increment_token_version
from app.schemas.user import (
    LoginModel,
    TokensResponse,
    UserRegisterModel,
    UserResponseModel,
    UserShortResponseModel
)
from app.services import security
from app.services.redis_session import redis_close_jwt_session
from app.services.token import (
    create_session,
    create_token,
    verify_token,
    get_user_from_jwt_refresh,
)
from app.core.config import settings

from app.services.user import get_current_user
from app.core.limiter import limiter
bearer_scheme = HTTPBearer()

auth_router = APIRouter(prefix="/auth", tags=["AUTH"])


@auth_router.post("/register", status_code=status.HTTP_201_CREATED)
async def user_register(
    form: UserRegisterModel,
    session: AsyncSession = Depends(get_async_db),
) -> UserResponseModel:
    user = await get_user_by_email(email=form.email, session=session)
    if user is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User already exists",
        )

    user = User(
        email=form.email,
        password_hash=security.password_hashed(form.password),
    )

    try:
        session.add(user)
        await session.commit()
        return UserResponseModel.model_validate(user)
    except IntegrityError:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already exists",
        )


@auth_router.post("/login", status_code=status.HTTP_200_OK)
async def login(
    form: LoginModel,
    response: Response,
    request: Request,
    session: AsyncSession = Depends(get_async_db),
) -> TokensResponse:
    user = await get_user_by_email(email=form.email, session=session)
    if user is None or not security.verify_password(form.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Wrong credentials",
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User is not active"
        )
   
    access_token, refresh_token = create_session(sub=user.id, token_version=user.token_version)
    return TokensResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
    )


@auth_router.post("/refresh")
async def release_access_token(
    request: Request,
    credential: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    session: AsyncSession = Depends(get_async_db),
) -> TokensResponse:
    token = credential.credentials
    # перевіряє refresh-токен і атомарно закриває стару сесію
    is_session_closed = await redis_close_jwt_session(
        redis_client=request.app.state.redis,
        token=token,
        token_type="refresh",
    )
    if not is_session_closed:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not Authorized",
        )

    # нова пара: новий session_id, старий термін сесії
    payload = verify_token(token, "refresh")
    user = await get_user_by_id(id = int(payload.get('sub')), session=session)
    if payload.get('token_version') != user.token_version:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User is not authorized"
        )
    if user is None or not user.is_active:
        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail="User is not active"
        ) 
    new_session_id = token_hex(16)
    access_token = create_token(
        sub=payload["sub"],
        session_id=new_session_id,
        token_type="access",
        session_exp=payload["session_exp"],
        token_version=payload.get('token_version')
    )
    refresh_token = create_token(
        sub=payload["sub"],
        session_id=new_session_id,
        token_type="refresh",
        session_exp=payload["session_exp"],
        token_version=payload.get('token_version')
    )
    return TokensResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
    )

@auth_router.get("/me", status_code=status.HTTP_200_OK, response_model=UserShortResponseModel)
async def me(user: User = Depends(get_current_user)
            ) -> UserShortResponseModel:
    return user
    


@auth_router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    request: Request,
    credential = Depends(bearer_scheme)
):
    await redis_close_jwt_session(
        redis_client=request.app.state.redis,
        token=credential.credentials,
    )