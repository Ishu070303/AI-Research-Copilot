"""Quality check node — evaluates analysis completeness and routes accordingly."""
import json
import logging
from anthropic import Anthropic
from app.config import settings, get_api_key
from app.workflow.state import WorkflowState

logger = logging.getLogger(__name__)

_SYSTEM_PROMPT = """You are a quality reviewer evaluating a sales research report.
Check if the analysis adequately covers all required sections with substantive content.

Return ONLY JSON:
{
  "passed": true/false,
  "score": 0-10,
  "feedback": "specific description of what is missing or what targeted search would help"
}

IMPORTANT: Pass (passed=true) when ANY of these apply:
- The company has limited public web presence and the analysis reflects everything that could realistically be found
- All major sections have meaningful content (even if brief) that helps a salesperson

Fail (passed=false) ONLY when the analysis is clearly incomplete despite data being available:
- company_overview is fewer than 30 words AND this is a well-known company
- suggested_discovery_questions has fewer than 3 items
- suggested_outreach_strategy is completely generic with no company-specific details

For small/obscure companies with limited web presence, a score of 5+ with honest unknowns listed should PASS."""


def quality_check_node(state: WorkflowState) -> WorkflowState:
    """Evaluate analysis quality. Sets quality_passed for conditional routing.

    IMPORTANT: retry_count is incremented HERE (in the node) not in the routing
    function. LangGraph only persists state returned from nodes, not mutations
    made inside routing/edge functions.
    """
    logger.info(
        "[quality_check] Starting for session %s (retry_count=%d)",
        state["session_id"],
        state["retry_count"],
    )
    state["current_step"] = "quality_check"

    try:
        client = Anthropic(api_key=get_api_key())
        analysis = state.get("analysis") or {}
        inputs = state["inputs"]
        current_retry = state.get("retry_count", 0)

        # If we've already retried max times, force pass to avoid infinite loop
        if current_retry >= settings.max_researcher_retries:
            logger.info("[quality_check] Max retries reached — forcing pass")
            state["quality_passed"] = True
            state["quality_feedback"] = "Max retries reached; proceeding with available data."
            return state

        user_msg = (
            f"Objective: {inputs['objective']}\n\n"
            f"Analysis to review:\n{json.dumps(analysis, indent=2)}"
        )

        response = client.messages.create(
            model=settings.llm_model_fast,
            max_tokens=512,
            system=_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_msg}],
        )

        content = response.content[0].text.strip()
        start = content.find("{")
        end = content.rfind("}") + 1
        result = json.loads(content[start:end])

        passed: bool = result.get("passed", False)
        feedback: str = result.get("feedback", "")
        score: int = result.get("score", 0)

        logger.info("[quality_check] Score=%d, Passed=%s", score, passed)

        state["quality_passed"] = passed
        state["quality_feedback"] = feedback

        # Increment retry_count HERE so the routing function reads the updated value.
        # Routing functions cannot persist state mutations — only node return values are saved.
        if not passed:
            state["retry_count"] = current_retry + 1
            logger.info(
                "[quality_check] Quality low (score=%d) — will retry researcher (%d/%d)",
                score,
                state["retry_count"],
                settings.max_researcher_retries,
            )

    except Exception as exc:
        logger.error("[quality_check] Failed: %s", exc, exc_info=True)
        state["errors"].append({"node": "quality_check", "error": str(exc)})
        state["quality_passed"] = True
        state["quality_feedback"] = f"Quality check error (skipped): {exc}"

    return state


def should_retry_research(state: WorkflowState) -> str:
    """Conditional edge: route back to researcher or forward to report_generator.

    retry_count has already been incremented by quality_check_node, so we
    just read it here — do NOT mutate state in this function.
    """
    passed = state.get("quality_passed", True)
    retry_count = state.get("retry_count", 0)
    max_retries = settings.max_researcher_retries

    if not passed and retry_count <= max_retries:
        logger.info("[quality_check] Routing → researcher (retry %d/%d)", retry_count, max_retries)
        return "researcher"

    logger.info("[quality_check] Routing → report_generator (passed=%s, retry=%d)", passed, retry_count)
    return "report_generator"
