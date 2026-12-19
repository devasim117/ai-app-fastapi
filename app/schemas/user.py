from pydantic import BaseModel, Field, EmailStr, ConfigDict
from typing import List
from datetime import datetime

class UserRequest(BaseModel):
    email: str = Field(
        min_length=5,
        max_length=50,
        description="user email"
    )
    password:str = Field(
        min_length=6,
        max_length=20,
        description="message set by user"
    )

class UserCreate(BaseModel):
    email: EmailStr
    full_name: str | None = Field(
        min_length=5,
        max_length=50,
        description="user email"
    )
    password: str = Field(
        min_length=6,
        max_length=20,
        description="message set by user"
    )

class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int 
    email: str
    full_name: str | None
    is_active: bool
    created_at: datetime

class UserList(BaseModel):
    users:List[UserResponse]

class UserInfo(BaseModel):
    id:str
    name:str

