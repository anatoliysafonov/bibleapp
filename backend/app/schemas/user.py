from typing import Literal

from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

class UserRegisterModel(BaseModel):
    email: EmailStr 
    password: str

class UserShortResponseModel(BaseModel):
    id: int
    email: EmailStr
    created_at: datetime
    is_active: bool
    token_version: int

    model_config = ConfigDict(from_attributes=True)

class UserResponseModel(UserShortResponseModel):

    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class LoginModel(BaseModel):
    email: EmailStr
    password: str



class TokensResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: Literal["bearer"]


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
    