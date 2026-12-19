from fastapi import APIRouter, Depends
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.ai_service import AIservice
from app.utils.ai_service import get_ai_service

router = APIRouter(
    prefix="/chats",
    tags=["Chats"]
)

@router.get("")
async def chat(request:ChatRequest, ai: AIservice = Depends(get_ai_service)):
    response = await ai.generate(request.prompt)
    return response
