"""Session CRUD endpoints."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.api.deps import get_db
from app.db.repository import SessionRepository, ReportRepository
from app.schemas.session import SessionCreate, SessionResponse, SessionListResponse, ReportSections

router = APIRouter(prefix="/sessions", tags=["sessions"])


@router.post("", response_model=SessionResponse, status_code=201)
def create_session(body: SessionCreate, db: Session = Depends(get_db)) -> SessionResponse:
    """Create a new research session."""
    repo = SessionRepository(db)
    session = repo.create(
        company_name=body.company_name,
        website=body.website,
        objective=body.objective,
    )
    return _to_response(session, db)


@router.get("", response_model=SessionListResponse)
def list_sessions(skip: int = 0, limit: int = 50, db: Session = Depends(get_db)) -> SessionListResponse:
    """Return paginated list of all sessions."""
    repo = SessionRepository(db)
    sessions = repo.list_all(skip=skip, limit=limit)
    return SessionListResponse(
        sessions=[_to_response(s, db) for s in sessions],
        total=len(sessions),
    )


@router.get("/{session_id}", response_model=SessionResponse)
def get_session(session_id: str, db: Session = Depends(get_db)) -> SessionResponse:
    """Return a single session with its report if available."""
    repo = SessionRepository(db)
    session = repo.get(session_id)
    return _to_response(session, db)


def _to_response(session, db: Session) -> SessionResponse:
    """Convert ORM Session to response schema, attaching report if present."""
    report_repo = ReportRepository(db)
    report_orm = report_repo.get(session.id)
    report_sections = None
    if report_orm and report_orm.sections:
        try:
            report_sections = ReportSections(**report_orm.sections)
        except Exception:
            report_sections = None
    return SessionResponse(
        id=session.id,
        company_name=session.company_name,
        website=session.website,
        objective=session.objective,
        status=session.status,
        created_at=session.created_at,
        updated_at=session.updated_at,
        report=report_sections,
    )
