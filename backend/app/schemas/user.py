from typing import Literal

from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr

from app.models.models import User

class UserRegisterModel(BaseModel):
    email: str
    password: str

class UserShortResponseModel(BaseModel):
    id: int
    email: EmailStr
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class UserResponseModel(UserShortResponseModel):

    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class LoginModel(BaseModel):
    email: str
    password: str



class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = Literal["bearer"]


class RefreshTokenRequest(BaseModel):
    refresh_token: str


class AccessTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class PasswordChageModel(BaseModel):
    old_password: str
    new_password: str

    

class PasswordForgotModel(BaseModel):
    email: EmailStr
    