from fastapi import APIRouter
from app.schemas.chat import ChatRequest, ChatResponse

router = APIRouter(
    prefix="/chats",
    tags=["Chats"]
)

@router.post("",response_model=ChatResponse)
def chat(request:ChatRequest):
    ai_response = f"you said: created content"
    return ChatResponse(message=ai_response, model=request.config )
