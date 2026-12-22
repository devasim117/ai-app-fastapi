from pydantic import BaseModel, Field


class MessageRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=4000)
