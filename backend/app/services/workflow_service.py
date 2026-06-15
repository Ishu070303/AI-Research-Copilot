"""Orchestrates LangGraph execution and persists intermediate state to DB."""
import logging
from sqlalchemy.orm import Session as DBSession
from app.workflow.graph import compiled_graph, GRAPH_RUN_CONFIG
from app.workflow.state import WorkflowState
from app.db.repository import SessionRepository, WorkflowStepRepository, ReportRepository
from app.core.exceptions import WorkflowExecutionError
from app.core import cancellation

logger = logging.getLogger(__name__)

# Order matches the graph topology for step tracking
_STEP_ORDER = ["planner", "researcher", "analyzer", "quality_check", "report_generator"]


def run_workflow_streaming(session_id: str, db: DBSession) -> None:
    """Streaming variant that updates step status in real-time as graph executes.

    This is the primary path called by the background task.
    """
    session_repo = SessionRepository(db)
    step_repo = WorkflowStepRepository(db)
    report_repo = ReportRepository(db)

    logger.info("[workflow_service] Starting streaming workflow for session %s", session_id)
    session_repo.update_status(session_id, "running")

    for step_name in _STEP_ORDER:
        step_repo.upsert_step(session_id, step_name, "pending")

    session = session_repo.get(session_id)
    initial_state: WorkflowState = {
        "session_id": session_id,
        "inputs": {
            "company_name": session.company_name,
            "website": session.website,
            "objective": session.objective,
        },
        "plan": None,
        "raw_findings": None,
        "analysis": None,
        "quality_feedback": None,
        "quality_passed": None,
        "retry_count": 0,
        "report": None,
        "errors": [],
        "current_step": "planner",
    }

    final_state: WorkflowState = initial_state

    try:
        for event in compiled_graph.stream(initial_state, config=GRAPH_RUN_CONFIG, stream_mode="updates"):
            # Check for cancellation between every node
            if cancellation.is_cancelled(session_id):
                logger.info("[workflow_service] Session %s cancelled — stopping after current node", session_id)
                break

            for node_name, node_updates in event.items():
                if node_name == "__end__":
                    continue
                # Mark previous steps complete, current as running
                step_repo.upsert_step(session_id, node_name, "running")
                # Merge updates into tracked state
                final_state = {**final_state, **node_updates}
                # Check if node recorded an error
                node_errors = [e for e in final_state.get("errors", []) if e.get("node") == node_name]
                error_msg = node_errors[-1]["error"] if node_errors else None
                status = "failed" if error_msg else "completed"
                # Build a lean output dict (no large text blobs — just metadata)
                output = _summarize_node_output(node_name, final_state)
                step_repo.upsert_step(session_id, node_name, status, output=output, error=error_msg)
                logger.info("[workflow_service] Node '%s' %s", node_name, status)

    except Exception as exc:
        logger.error("[workflow_service] Streaming failed: %s", exc, exc_info=True)
        session_repo.update_status(session_id, "failed")
        raise WorkflowExecutionError(str(exc), session_id=session_id) from exc

    # If cancelled, keep the "cancelled" status already written by the cancel endpoint
    if cancellation.is_cancelled(session_id):
        logger.info("[workflow_service] Session %s stopped due to cancellation", session_id)
        return

    report = final_state.get("report") or final_state.get("analysis") or {}
    if report:
        report_repo.save(session_id, report)

    has_critical_errors = any(
        e.get("node") in ("planner", "analyzer", "report_generator")
        for e in final_state.get("errors", [])
    )
    final_status = "failed" if (has_critical_errors and not report) else "completed"
    session_repo.update_status(session_id, final_status)
    logger.info("[workflow_service] Session %s finished with status '%s'", session_id, final_status)


def _summarize_node_output(node_name: str, state: dict) -> dict:
    """Build a small summary dict for storing as the step output (avoids huge JSON in DB)."""
    summary: dict = {}
    if node_name == "planner":
        plan = state.get("plan") or []
        summary = {"focus_areas_count": len(plan), "focus_areas": plan}
    elif node_name == "researcher":
        findings = state.get("raw_findings") or []
        summary = {"findings_count": len(findings)}
    elif node_name == "analyzer":
        analysis = state.get("analysis") or {}
        summary = {"sections_present": list(analysis.keys())}
    elif node_name == "quality_check":
        summary = {
            "passed": state.get("quality_passed"),
            "feedback": state.get("quality_feedback"),
            "retry_count": state.get("retry_count", 0),
        }
    elif node_name == "report_generator":
        report = state.get("report") or {}
        summary = {"report_sections": list(report.keys())}
    return summary
