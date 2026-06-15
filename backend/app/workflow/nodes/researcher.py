"""Researcher node — fetches website content and search results for each focus area."""
import logging
from app.workflow.state import WorkflowState
from app.workflow.tools.web_search import fetch_website, parallel_search

logger = logging.getLogger(__name__)


def researcher_node(state: WorkflowState) -> WorkflowState:
    """Gather raw data from the company website and parallel web searches.

    Searches run concurrently so total wait time ≈ one search timeout, not N×timeout.
    On retry, quality_feedback is included as an extra context block.
    """
    logger.info(
        "[researcher] Starting for session %s (retry_count=%d)",
        state["session_id"],
        state["retry_count"],
    )
    state["current_step"] = "researcher"

    try:
        inputs = state["inputs"]
        plan = state.get("plan") or []
        quality_feedback = state.get("quality_feedback") or ""
        findings: list[dict] = []

        # Always fetch the company homepage
        logger.info("[researcher] Fetching website: %s", inputs["website"])
        homepage_text = fetch_website(inputs["website"])
        findings.append({
            "focus_area": "Company Website",
            "source": inputs["website"],
            "content": homepage_text,
        })

        # Run searches in parallel (capped at _MAX_SEARCHES to avoid DDG rate-limiting)
        search_results = parallel_search(inputs["company_name"], plan)
        findings.extend(search_results)

        # On retry, add feedback as an explicit context block so analyzer knows what to improve
        if quality_feedback and state["retry_count"] > 0:
            findings.append({
                "focus_area": "[quality_feedback]",
                "source": "internal",
                "content": f"Previous review found these gaps to address: {quality_feedback}",
            })

        state["raw_findings"] = findings
        logger.info("[researcher] Collected %d finding blocks", len(findings))

    except Exception as exc:
        logger.error("[researcher] Failed: %s", exc, exc_info=True)
        state["errors"].append({"node": "researcher", "error": str(exc)})
        if state.get("raw_findings") is None:
            state["raw_findings"] = []

    return state
