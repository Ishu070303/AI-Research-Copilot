"""Data access layer — all DB reads/writes go through here, never directly in routes."""
from datetime import datetime, timezone
from typing import Optional
from sqlalchemy.orm import Session as DBSession
from app.db.models import Session, WorkflowStep, Report, ChatMessage
from app.core.exceptions import SessionNotFound


class SessionRepository:
    """CRUD operations for research sessions."""

    def __init__(self, db: DBSession) -> None:
        self.db = db

    def create(self, company_name: str, website: str, objective: str) -> Session:
        """Create and persist a new session."""
        session = Session(company_name=company_name, website=website, objective=objective)
        self.db.add(session)
        self.db.commit()
        self.db.refresh(session)
        return session

    def get(self, session_id: str) -> Session:
        """Return a session by ID or raise SessionNotFound."""
        session = self.db.query(Session).filter(Session.id == session_id).first()
        if not session:
            raise SessionNotFound(session_id)
        return session

    def list_all(self, skip: int = 0, limit: int = 50) -> list[Session]:
        """Return all sessions ordered by creation time (newest first)."""
        return (
            self.db.query(Session)
            .order_by(Session.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def update_status(self, session_id: str, status: str) -> Session:
        """Update session status."""
        session = self.get(session_id)
        session.status = status
        session.updated_at = datetime.now(timezone.utc)
        self.db.commit()
        self.db.refresh(session)
        return session


class WorkflowStepRepository:
    """CRUD for workflow step tracking (progress + recoverability)."""

    def __init__(self, db: DBSession) -> None:
        self.db = db

    def upsert_step(
        self,
        session_id: str,
        step_name: str,
        status: str,
        output: Optional[dict] = None,
        error: Optional[str] = None,
    ) -> WorkflowStep:
        """Create or update a workflow step record."""
        existing = (
            self.db.query(WorkflowStep)
            .filter(WorkflowStep.session_id == session_id, WorkflowStep.step_name == step_name)
            .first()
        )
        now = datetime.now(timezone.utc)
        if existing:
            existing.status = status
            if output is not None:
                existing.output = output
            if error is not None:
                existing.error = error
            if status == "running":
                existing.started_at = now
            elif status in ("completed", "failed"):
                existing.completed_at = now
            self.db.commit()
            self.db.refresh(existing)
            return existing
        else:
            step = WorkflowStep(
                session_id=session_id,
                step_name=step_name,
                status=status,
                output=output,
                error=error,
                started_at=now if status == "running" else None,
                completed_at=now if status in ("completed", "failed") else None,
            )
            self.db.add(step)
            self.db.commit()
            self.db.refresh(step)
            return step

    def get_steps_for_session(self, session_id: str) -> list[WorkflowStep]:
        """Return all workflow steps for a session in insertion order."""
        return (
            self.db.query(WorkflowStep)
            .filter(WorkflowStep.session_id == session_id)
            .order_by(WorkflowStep.id)
            .all()
        )

    def get_current_step(self, session_id: str) -> Optional[WorkflowStep]:
        """Return the most recently updated step."""
        return (
            self.db.query(WorkflowStep)
            .filter(WorkflowStep.session_id == session_id)
            .order_by(WorkflowStep.id.desc())
            .first()
        )


class ReportRepository:
    """CRUD for final reports."""

    def __init__(self, db: DBSession) -> None:
        self.db = db

    def save(self, session_id: str, sections: dict) -> Report:
        """Insert or replace the report for a session."""
        existing = self.db.query(Report).filter(Report.session_id == session_id).first()
        if existing:
            existing.sections = sections
            self.db.commit()
            self.db.refresh(existing)
            return existing
        report = Report(session_id=session_id, sections=sections)
        self.db.add(report)
        self.db.commit()
        self.db.refresh(report)
        return report

    def get(self, session_id: str) -> Optional[Report]:
        """Return the report for a session, or None if not yet generated."""
        return self.db.query(Report).filter(Report.session_id == session_id).first()


class ChatRepository:
    """CRUD for chat messages."""

    def __init__(self, db: DBSession) -> None:
        self.db = db

    def add_message(self, session_id: str, role: str, content: str) -> ChatMessage:
        """Persist a chat message."""
        msg = ChatMessage(session_id=session_id, role=role, content=content)
        self.db.add(msg)
        self.db.commit()
        self.db.refresh(msg)
        return msg

    def get_history(self, session_id: str) -> list[ChatMessage]:
        """Return all messages for a session in chronological order."""
        return (
            self.db.query(ChatMessage)
            .filter(ChatMessage.session_id == session_id)
            .order_by(ChatMessage.created_at)
            .all()
        )
