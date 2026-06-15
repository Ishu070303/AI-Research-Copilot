"""Follow-up chat endpoints."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.api.deps import get_db
from app.db.repository import SessionRepository, ChatRepository
from app.schemas.chat import ChatMessageCreate, ChatMessageResponse, ChatHistoryResponse
from app.services.chat_service import handle_chat

router = APIRouter(prefix="/sessions", tags=["chat"])


@router.post("/{session_id}/chat", response_model=ChatMessageResponse)
def send_message(
    session_id: str,
    body: ChatMessageCreate,
    db: Session = Depends(get_db),
) -> ChatMessageResponse:
    """Send a follow-up message and receive an AI reply."""
    # Validate session exists
    SessionRepository(db).get(session_id)

    reply = handle_chat(session_id, body.content, db)

    # Return the assistant message that was just persisted
    chat_repo = ChatRepository(db)
    messages = chat_repo.get_history(session_id)
    last_assistant = next(
        (m for m in reversed(messages) if m.role == "assistant"),
        None,
    )
    return ChatMessageResponse.model_validate(last_assistant)


@router.get("/{session_id}/chat", response_model=ChatHistoryResponse)
def get_chat_history(session_id: str, db: Session = Depends(get_db)) -> ChatHistoryResponse:
    """Return the full chat history for a session."""
    SessionRepository(db).get(session_id)
    chat_repo = ChatRepository(db)
    messages = chat_repo.get_history(session_id)
    return ChatHistoryResponse(
        session_id=session_id,
        messages=[ChatMessageResponse.model_validate(m) for m in messages],
    )
