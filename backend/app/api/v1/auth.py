from secrets import token_hex, token_urlsafe
import hashlib

from fastapi import (
    APIRouter,
    Depends,
    Header,
    HTTPException,
    Request,
    status,
)
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import EmailStr

from app.services.email import EmailService

from app.core.database import get_async_db
from app.services.redis_session import redis_close_jwt_session
from app.models.models import User
from app.repositories.user import get_user_by_email, get_user_by_id
from app.schemas.user import (
    AccessTokenResponse,
    LoginModel,
    PasswordChageModel,
    TokenResponse,
    UserRegisterModel,
    UserResponseModel,
    UserShortResponseModel,
    PasswordForgotModel,
)
from app.services.token import (
    create_access_token,
    create_refresh_token,
    get_user_sub_from_jwt,
    verify_token,
)
from app.services import security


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

    user: User = User(
        email=form.email,
        password_hash=security.password_hashed(form.password),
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
            detail="Email already exixsted",
        )


@auth_router.post("/login", status_code=status.HTTP_200_OK)
async def login(
    form: LoginModel,
    request: Request,
    session: AsyncSession = Depends(get_async_db),
) -> TokenResponse:
    user = await get_user_by_email(email=form.email, session=session)
    if user is None or not security.verify_password(
        form.password,
        user.password_hash,
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Wrong chedentioals",
        )
    session_id = token_hex(16)
    access_token = create_access_token(user.id, session_id = session_id)
    refresh_token = create_refresh_token(user.id, session_id = session_id)

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
    )


@auth_router.post("/refresh", response_model=AccessTokenResponse)
async def release_access_token(
    request: Request,
    refresh_token: str = Header(),
    access_payload: dict = Depends(get_user_sub_from_jwt),
    session: AsyncSession = Depends(get_async_db),
) -> AccessTokenResponse:
    refresh_payload = verify_token(refresh_token, token_type='refresh')
    sub = int(refresh_payload.get('sub'))
    user = await get_user_by_id(id = sub, session=session)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
        )
    session_id = refresh_payload.get('session_id')
    if refresh_payload.get('session_id') != access_payload.get('session_id') or  \
       refresh_payload.get('sub') != access_payload.get('sub'):
            
            raise HTTPException (
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Access denided"
            )
    new_token = create_access_token(sub = sub, session_id=session_id)
    await redis_close_jwt_session(
        redis_client = request.app.state.redis,
        access_token = access_payload['token'],
    )
    return AccessTokenResponse(access_token = new_token)


@auth_router.get("/me",
    response_model=UserShortResponseModel,
    status_code=status.HTTP_200_OK,
)
async def get_current_user(
    payload: dict = Depends(get_user_sub_from_jwt),
    session: AsyncSession = Depends(get_async_db),
):
    sub = int(payload.get("sub"))
    user = await get_user_by_id(id=sub, session=session)
    if user is None or user.is_active is False:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    return UserShortResponseModel.model_validate(user)


@auth_router.put("/password-change", status_code=status.HTTP_200_OK)
async def change_password(
    form: PasswordChageModel,
    request: Request,
    payload: dict = Depends(get_user_sub_from_jwt),
    session: AsyncSession = Depends(get_async_db),
):
    sub = int(payload.get('sub'))
    token:str = payload.get('token')
    user = await get_user_by_id(id = sub, session=session)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    if security.verify_password(
        plain=form.new_password,
        hashed=user.password_hash,
    ):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="New password must be different that current password",
        )

    user.password_hash = security.password_hashed(
        password=form.new_password,
    )
    try:
        session.add(user)
        await session.commit()
        await session.refresh(user)
    except IntegrityError:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="...",
        )

    await redis_close_jwt_session(
        redis_client=request.app.state.redis,
        access_token=token,
    )
    return {"message": "password has been changed"}


@auth_router.get("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    request: Request,
    credential: HTTPAuthorizationCredentials = Depends(bearer_scheme)):
    token = credential.credentials
    await redis_close_jwt_session(
        redis_client=request.app.state.redis,
        access_token=token,
    )


