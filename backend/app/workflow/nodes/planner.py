"""Planner node — produces a structured research plan from session inputs."""
import json
import logging
from anthropic import Anthropic
from app.config import settings, get_api_key
from app.workflow.state import WorkflowState

logger = logging.getLogger(__name__)

_SYSTEM_PROMPT = """You are an expert sales research strategist. Given a company name,
their website URL, and the salesperson's objective, create a focused research plan.

Return ONLY a JSON array of 6-8 specific focus areas/questions to research. Each item
should be a concrete research question that will help the salesperson prepare. Example:
["What are their core products and pricing model?", "Who are their primary customers?", ...]"""


def planner_node(state: WorkflowState) -> WorkflowState:
    """Generate a research plan based on session inputs.

    Uses the fast/cheap model since this is a lightweight planning task.
    """
    logger.info("[planner] Starting for session %s", state["session_id"])
    state["current_step"] = "planner"

    try:
        client = Anthropic(api_key=get_api_key())
        inputs = state["inputs"]
        user_msg = (
            f"Company: {inputs['company_name']}\n"
            f"Website: {inputs['website']}\n"
            f"Objective: {inputs['objective']}\n\n"
            "Create a research plan as a JSON array of focus areas."
        )

        response = client.messages.create(
            model=settings.llm_model_fast,
            max_tokens=1024,
            system=_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_msg}],
        )

        content = response.content[0].text.strip()
        # Parse the JSON array from the response
        start = content.find("[")
        end = content.rfind("]") + 1
        plan: list[str] = json.loads(content[start:end]) if start >= 0 else []

        if not plan:
            # Fallback plan if LLM returns unexpected format
            plan = [
                f"Overview and core business model of {inputs['company_name']}",
                "Products, services and pricing structure",
                "Target customer segments and use cases",
                "Recent news, funding, or business signals",
                "Competitors and market positioning",
                "Potential risks or challenges",
                f"How {inputs['objective']} aligns with their needs",
                "Key decision makers and company culture",
            ]

        state["plan"] = plan
        logger.info("[planner] Generated %d focus areas", len(plan))

    except Exception as exc:
        logger.error("[planner] Failed: %s", exc, exc_info=True)
        state["errors"].append({"node": "planner", "error": str(exc)})
        # Provide a basic fallback plan so the workflow can continue
        state["plan"] = [
            f"General overview of {state['inputs']['company_name']}",
            "Products and services",
            "Target market",
            "Business signals",
            "Potential fit with objective",
        ]

    return state
