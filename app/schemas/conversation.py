from typing import Optional

from pydantic import BaseModel, Field

from app.schemas.message import MessageRequest


class ConversationCreate(BaseModel):
    title: str = Field(min_length=1, max_length=50)
    message: str = MessageRequest


class ConversationResponse(BaseModel):
    title: str = Field(min_length=1, max_length=50)


# For PUT: Requires all editable fields
class ConversationPut(BaseModel):
    title: str = Field(min_length=1, max_length=50)


# For PATCH: Every field is optional (defaults to None)
class ConversationPatch(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=50)
