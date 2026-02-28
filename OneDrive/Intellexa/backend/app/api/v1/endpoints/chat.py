from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.core.database import get_postgres_session
from app.models.user import User
from app.schemas.chat import ChatMessage, ChatRequest, ChatResponse
from app.services.chat import ChatService

router = APIRouter()


async def get_current_user(
    db: AsyncSession = Depends(get_postgres_session)
) -> User:
    # TODO: Implement JWT token verification
    # For now, return a dummy user
    return User(
        id="dummy-id",
        email="user@example.com",
        name="Test User",
        organization_id="dummy-org-id"
    )


@router.post("/", response_model=ChatResponse)
async def chat(
    chat_request: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_postgres_session)
):
    """Send a chat message and get AI response"""
    chat_service = ChatService(db)
    response = await chat_service.process_chat_message(
        chat_request.message,
        current_user.organization_id,
        chat_request.filters
    )
    return response


@router.get("/history", response_model=List[ChatMessage])
async def get_chat_history(
    limit: int = 50,
    offset: int = 0,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_postgres_session)
):
    """Get chat history for the current user"""
    chat_service = ChatService(db)
    history = await chat_service.get_chat_history(
        current_user.id,
        current_user.organization_id,
        limit,
        offset
    )
    return history


@router.delete("/history")
async def clear_chat_history(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_postgres_session)
):
    """Clear chat history for the current user"""
    chat_service = ChatService(db)
    await chat_service.clear_chat_history(current_user.id, current_user.organization_id)
    return {"message": "Chat history cleared successfully"}
