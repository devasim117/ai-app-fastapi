from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field

Gender = Literal["male", "female", "other", "prefer_not_to_say"]


class UserRequest(BaseModel):
    email: EmailStr = Field(description="User email address")
    password: str = Field(min_length=6, max_length=128, description="User password")


class UserCreate(BaseModel):
    email: EmailStr
    username: str = Field(
        min_length=3,
        max_length=50,
        pattern=r"^[a-zA-Z0-9_.-]+$",
        description="Unique username",
    )
    password: str = Field(min_length=6, max_length=128, description="User password")
    full_name: str | None = Field(default=None, min_length=1, max_length=50)
    gender: Gender | None = Field(default=None)


class UserUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    username: str = Field(
        min_length=3,
        max_length=50,
        pattern=r"^[a-zA-Z0-9_.-]+$",
        description="Unique username",
    )
    password: str = Field(min_length=6, max_length=128, description="User password")
    full_name: str | None = Field(default=None, min_length=1, max_length=50)
    gender: Gender | None = Field(default=None)


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    username: str | None = None
    full_name: str | None = None
    gender: Gender | None = None
    is_active: bool
    created_at: datetime


class UserList(BaseModel):
    users: list[UserResponse]


class UserInfo(BaseModel):
    id: str
    name: str


class UserLogin(BaseModel):
    email: str
    password: str
