"""Chat service — builds context from the report and calls the LLM for follow-up chat."""
import json
import logging
from anthropic import Anthropic
from sqlalchemy.orm import Session as DBSession
from app.config import settings, get_api_key
from app.db.repository import ChatRepository, ReportRepository, SessionRepository
from app.core.exceptions import SessionNotFound, LLMError

logger = logging.getLogger(__name__)

_SYSTEM_TEMPLATE = """You are an expert sales assistant helping a salesperson prepare for a meeting with {company_name}.

You have access to the following research report:
<report>
{report_json}
</report>

The salesperson's original objective was: {objective}

Answer questions conversationally, be specific and tactical, and always tie your answers back
to what you know about {company_name}. If asked something not in the report, say so clearly
but still try to help with general sales wisdom."""


def handle_chat(session_id: str, user_message: str, db: DBSession) -> str:
    """Process a user chat message and return the assistant's reply.

    Builds a full conversation history from DB so the LLM has multi-turn context.
    """
    session_repo = SessionRepository(db)
    chat_repo = ChatRepository(db)
    report_repo = ReportRepository(db)

    session = session_repo.get(session_id)

    # Build system prompt with report context
    report = report_repo.get(session_id)
    report_json = json.dumps(report.sections, indent=2) if report else "{}"
    system_prompt = _SYSTEM_TEMPLATE.format(
        company_name=session.company_name,
        report_json=report_json,
        objective=session.objective,
    )

    # Retrieve conversation history
    history = chat_repo.get_history(session_id)
    messages = [{"role": msg.role, "content": msg.content} for msg in history]

    # Append the new user message
    messages.append({"role": "user", "content": user_message})

    # Persist user message before calling LLM
    chat_repo.add_message(session_id, "user", user_message)

    try:
        response = Anthropic(api_key=get_api_key()).messages.create(
            model=settings.llm_model_heavy,
            max_tokens=2048,
            system=system_prompt,
            messages=messages,
        )
        assistant_reply = response.content[0].text
    except Exception as exc:
        logger.error("[chat_service] LLM call failed: %s", exc, exc_info=True)
        raise LLMError(f"Chat LLM call failed: {exc}", original=exc) from exc

    # Persist assistant reply
    chat_repo.add_message(session_id, "assistant", assistant_reply)
    return assistant_reply
