from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.conversation import Conversation
from app.models.message import Message
from app.schemas.conversation import ConversationCreate, ConversationResponse

conversations = {}

router = APIRouter(prefix="/conversations", tags=["Conversations"])


@router.get("")
def get_conversations():
    return {"conversations": list(conversations.values())}


@router.post("", response_model=ConversationResponse)
def create_conversation(payload: ConversationCreate, db: Session = Depends(get_db)):
    try:
        conversation = payload.title.strip().lower()

        existing_con = db.execute(
            select(Conversation).where(Conversation.title == conversation)
        ).scalar_one_or_none()

        if existing_con:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Conversation is already exists",
            )

        new_conversation = Conversation(title=payload.title, user_id=1)

        db.add(new_conversation)
        db.flush()

        message = payload.message.strip()

        new_message = Message(
            role="user", content=message, conversation_id=new_conversation.id
        )

        db.add(new_message)
        db.commit()
        db.refresh(new_conversation)
        db.refresh(new_message)
    except IntegrityError:
        db.rollback(new_conversation)
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Conversation is already exists",
        )

    return new_conversation


@router.put("/{conversation_id}")
def replace_conversations(conversation_id: int, data: ConversationCreate):
    if conversation_id not in conversations:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found"
        )

    conversations[conversation_id]["title"] = data.title
    return {"conversations": conversation_id, "message": "replaced"}


@router.patch("/{conversation_id}")
def update_conversations(conversation_id: int, data: ConversationCreate):
    if conversation_id not in conversations:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found"
        )

    # Extract only the fields the user actually sent in the request
    conversations[conversation_id] = data.model_dump(exclude_unset=True)
    return {"conversations": conversation_id, "message": "partially updated"}


@router.delete("/{conversation_id}")
def delete_conversations(conversation_id: int):
    if conversation_id not in conversations:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Converation not found"
        )

    del conversations[conversation_id]
    return {"conversations": conversation_id, "message": "deleted"}
