"""Workflow trigger, progress polling, and cancellation endpoints."""
import logging
from fastapi import APIRouter, BackgroundTasks, Depends
from sqlalchemy.orm import Session
from app.api.deps import get_db
from app.db.repository import SessionRepository, WorkflowStepRepository
from app.db.database import SessionLocal
from app.schemas.workflow import RunResponse, ProgressResponse, WorkflowStepResponse, CancelResponse
from app.services.workflow_service import run_workflow_streaming
from app.core import cancellation

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/sessions", tags=["workflow"])


def _run_in_background(session_id: str) -> None:
    """Wrapper that creates its own DB session for the background task.

    FastAPI's BackgroundTasks run after the response is sent, so the
    request-scoped DB session from Depends(get_db) is already closed.
    We create a fresh session here to avoid using a closed connection.
    """
    db = SessionLocal()
    try:
        run_workflow_streaming(session_id, db)
    except Exception as exc:
        logger.error("Background workflow failed for %s: %s", session_id, exc, exc_info=True)
    finally:
        db.close()
        cancellation.clear(session_id)


@router.post("/{session_id}/run", response_model=RunResponse)
def trigger_workflow(
    session_id: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
) -> RunResponse:
    """Trigger the LangGraph research workflow as a background task."""
    session_repo = SessionRepository(db)
    session = session_repo.get(session_id)

    if session.status == "running":
        return RunResponse(session_id=session_id, message="Workflow already running")

    background_tasks.add_task(_run_in_background, session_id)
    return RunResponse(session_id=session_id, message="Workflow started")


@router.post("/{session_id}/cancel", response_model=CancelResponse)
def cancel_workflow(session_id: str, db: Session = Depends(get_db)) -> CancelResponse:
    """Cancel a running workflow.

    Sets the session status to 'cancelled' in the DB and signals the background
    worker to stop after its current node completes. If the session is not
    running, the status is still set to 'cancelled' so the frontend stays consistent.
    """
    session_repo = SessionRepository(db)
    session = session_repo.get(session_id)

    if session.status == "cancelled":
        return CancelResponse(session_id=session_id, message="Already cancelled")

    if session.status == "completed":
        return CancelResponse(session_id=session_id, message="Workflow already completed")

    # Signal the background thread to stop between nodes
    cancellation.request_cancel(session_id)
    session_repo.update_status(session_id, "cancelled")
    logger.info("Session %s marked for cancellation", session_id)

    return CancelResponse(session_id=session_id, message="Workflow cancelled")


@router.get("/{session_id}/progress", response_model=ProgressResponse)
def get_progress(session_id: str, db: Session = Depends(get_db)) -> ProgressResponse:
    """Poll the current workflow step and status for a session."""
    session_repo = SessionRepository(db)
    step_repo = WorkflowStepRepository(db)

    session = session_repo.get(session_id)
    steps = step_repo.get_steps_for_session(session_id)
    current_step = step_repo.get_current_step(session_id)

    return ProgressResponse(
        session_id=session_id,
        session_status=session.status,
        current_step=current_step.step_name if current_step else None,
        steps=[WorkflowStepResponse.model_validate(s) for s in steps],
    )
