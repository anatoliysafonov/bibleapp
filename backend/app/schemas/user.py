from typing import Literal

from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr

from app.models.models import User

class UserRegisterModel(BaseModel):
    email: str
    password: str


class UserResponseModel(BaseModel):
    id: int
    email: EmailStr
    created_at: datetime
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class LoginModel(BaseModel):
    email: str
    password: str



class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = Literal["bearer"]