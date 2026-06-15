"""ORM models for all database tables."""
import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Text, DateTime, Integer, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.db.database import Base


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _uuid() -> str:
    return str(uuid.uuid4())


class Session(Base):
    """A research session created by the user."""

    __tablename__ = "sessions"

    id = Column(String, primary_key=True, default=_uuid)
    company_name = Column(String, nullable=False)
    website = Column(String, nullable=False)
    objective = Column(Text, nullable=False)
    # pending | running | completed | failed
    status = Column(String, default="pending", nullable=False)
    created_at = Column(DateTime(timezone=True), default=_now, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=_now, onupdate=_now, nullable=False)

    workflow_steps = relationship("WorkflowStep", back_populates="session", cascade="all, delete-orphan")
    report = relationship("Report", back_populates="session", uselist=False, cascade="all, delete-orphan")
    chat_messages = relationship("ChatMessage", back_populates="session", cascade="all, delete-orphan")


class WorkflowStep(Base):
    """Tracks each LangGraph node execution for a session (enables progress polling & recoverability)."""

    __tablename__ = "workflow_steps"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String, ForeignKey("sessions.id"), nullable=False)
    step_name = Column(String, nullable=False)
    # pending | running | completed | failed
    status = Column(String, default="pending", nullable=False)
    output = Column(JSON, nullable=True)
    error = Column(Text, nullable=True)
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    session = relationship("Session", back_populates="workflow_steps")


class Report(Base):
    """Final structured report produced by the workflow."""

    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String, ForeignKey("sessions.id"), unique=True, nullable=False)
    # JSON blob with all report sections
    sections = Column(JSON, nullable=False)
    created_at = Column(DateTime(timezone=True), default=_now, nullable=False)

    session = relationship("Session", back_populates="report")


class ChatMessage(Base):
    """A single message in the follow-up chat for a session."""

    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String, ForeignKey("sessions.id"), nullable=False)
    # user | assistant
    role = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), default=_now, nullable=False)

    session = relationship("Session", back_populates="chat_messages")
