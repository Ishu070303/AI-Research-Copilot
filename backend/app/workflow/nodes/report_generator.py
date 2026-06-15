"""Report generator node — zero-cost pass-through.

The analyzer now produces the final polished report directly in one LLM call,
so this node simply copies analysis → report with no additional LLM call.
Keeping it as a distinct node preserves the graph structure and the step
tracking visible in the progress UI.
"""
import logging
from app.workflow.state import WorkflowState

logger = logging.getLogger(__name__)


def report_generator_node(state: WorkflowState) -> WorkflowState:
    """Copy the analyzer output to state['report'] — no LLM call needed."""
    logger.info("[report_generator] Finalising report for session %s", state["session_id"])
    state["current_step"] = "report_generator"

    analysis = state.get("analysis")
    if analysis:
        state["report"] = analysis
        logger.info("[report_generator] Report ready (%d sections)", len(analysis))
    else:
        logger.warning("[report_generator] No analysis found — report will be empty")
        state["report"] = {}

    return state
