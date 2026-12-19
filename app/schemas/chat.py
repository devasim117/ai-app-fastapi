from pydantic import BaseModel, Field, field_validator, model_validator
from app.schemas.user import UserInfo
from typing import Literal, List


class ChatRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=4000)


class ChatResponse(BaseModel):
    model: ModelConfig
    response: str

# class ChatRequest(BaseModel):
#     user: UserInfo
#     config: ModelConfig
#     messages: List[Message]

class Message(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str = Field(min_length=1)


class ModelConfig(BaseModel):
    name: str

    @field_validator("name",mode="before")
    @classmethod
    def validate_name(cls, value):
        value = value.strip()

        if not value:
            raise ValueError("Model name cannot be empty")
        return value

    temperature: float = Field(
        default=0.7,
        ge=0,
        le=2
    )

    max_tokens: int = Field(
        default=500,
        gt=0,
        le=4000
    )

    @model_validator(mode="after")
    def validate_sampling(self):
        if self.temperature > 0.7:
            raise ValueError("temperature higher then 0.7")
        return self
