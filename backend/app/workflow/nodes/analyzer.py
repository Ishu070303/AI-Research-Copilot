"""Analyzer node — synthesizes raw findings into the final polished report in one LLM call.

Combines what was previously two nodes (analyze + polish) into a single call so the
report_generator node becomes a zero-cost pass-through. This cuts total LLM time roughly
in half compared to two sequential heavy calls.
"""
import json
import logging
from anthropic import Anthropic
from app.config import settings, get_api_key
from app.workflow.state import WorkflowState

logger = logging.getLogger(__name__)

# Cap how much raw text we send to the LLM — keeps prompt small and response fast
_MAX_FINDING_CHARS = 3000   # per finding block
_MAX_TOTAL_CHARS = 18000    # total findings text budget

_SYSTEM_PROMPT = """You are a senior sales enablement expert. Analyze the research findings
and produce a FINAL, polished briefing JSON a salesperson can use immediately before a meeting.

Return ONLY this JSON structure, no markdown fences:
{
  "company_overview": "2-3 paragraph summary of what the company does, their stage, and key facts",
  "products_and_services": "concrete description of their product/service lineup and pricing if known",
  "target_customers": "who they sell to — industry, company size, persona, use cases",
  "business_signals": "recent news, funding rounds, partnerships, hiring trends, product launches, or strategic moves that create an opening",
  "risks_and_challenges": "competitive threats, market headwinds, or internal challenges relevant to the sales conversation",
  "suggested_discovery_questions": ["5-7 sharp, specific questions tailored to this company"],
  "suggested_outreach_strategy": "A ready-to-send opening paragraph (2-3 sentences) personalised to the salesperson's objective and what you know about this company",
  "unknowns": ["things that couldn't be found and would be valuable to learn"],
  "sources": ["urls referenced"]
}

If the company has limited public info, say so honestly in each section rather than making things up.
Be specific and tactical — generic observations are useless to a salesperson."""


def analyzer_node(state: WorkflowState) -> WorkflowState:
    """Synthesize raw findings into the final report in a single LLM call.

    The output is stored in both state['analysis'] and state['report'] so that
    report_generator_node can pass it through without a second LLM call.
    """
    logger.info("[analyzer] Starting for session %s", state["session_id"])
    state["current_step"] = "analyzer"

    try:
        client = Anthropic(api_key=get_api_key())
        inputs = state["inputs"]
        raw_findings = state.get("raw_findings") or []

        # Build a trimmed research dump so the prompt stays within a fast response window
        findings_parts: list[str] = []
        total_chars = 0
        sources: list[str] = []

        for f in raw_findings:
            content = f["content"][:_MAX_FINDING_CHARS]
            block = f"\n\n--- {f['focus_area']} ---\nSource: {f['source']}\n{content}"
            if total_chars + len(block) > _MAX_TOTAL_CHARS:
                break
            findings_parts.append(block)
            total_chars += len(block)
            if not f["source"].startswith("web_search:") and not f["source"].startswith("internal"):
                sources.append(f["source"])

        findings_text = "".join(findings_parts)

        user_msg = (
            f"Company: {inputs['company_name']}\n"
            f"Website: {inputs['website']}\n"
            f"Salesperson's objective: {inputs['objective']}\n\n"
            f"RESEARCH FINDINGS:{findings_text}\n\n"
            "Produce the final sales briefing JSON."
        )

        response = client.messages.create(
            model=settings.llm_model_heavy,
            max_tokens=settings.llm_max_tokens,  # use full budget — truncation causes JSON parse errors
            system=_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_msg}],
        )

        content = response.content[0].text.strip()
        if content.startswith("```"):
            content = content.split("\n", 1)[1]
            content = content.rsplit("```", 1)[0]

        analysis: dict = _parse_json_safe(content)

        # Ensure the company website is always in sources
        if "sources" not in analysis or not analysis["sources"]:
            analysis["sources"] = [inputs["website"]] + sources
        elif inputs["website"] not in analysis["sources"]:
            analysis["sources"].insert(0, inputs["website"])

        # Store in both fields — report_generator will just pass this through
        state["analysis"] = analysis
        logger.info("[analyzer] Analysis complete with %d sections", len(analysis))

    except json.JSONDecodeError as exc:
        logger.error("[analyzer] JSON parse failed (truncated response?): %s", exc)
        state["errors"].append({"node": "analyzer", "error": f"JSON parse error: {exc}"})
        state["analysis"] = _fallback_analysis(state)
    except Exception as exc:
        logger.error("[analyzer] Failed: %s", exc, exc_info=True)
        state["errors"].append({"node": "analyzer", "error": str(exc)})
        state["analysis"] = _fallback_analysis(state)

    return state


def _parse_json_safe(text: str) -> dict:
    """Try to parse JSON, recovering from truncated responses before giving up.

    When Claude hits max_tokens mid-JSON, the string ends abruptly. We try to
    close any open structures so the partial data isn't lost entirely.
    """
    # Fast path — valid JSON
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Attempt to salvage truncated JSON by finding the last complete key-value pair
    # and closing any open brackets/braces
    try:
        # Find the last position of a complete string value (ends with '" or '],')
        # Walk backwards to find a safe cut point
        cut = len(text)
        for delimiter in ('",', '",\n', '],', '],\n'):
            pos = text.rfind(delimiter)
            if pos > 0:
                cut = min(cut, pos + len(delimiter) - 1)  # keep up to the comma

        salvaged = text[:cut].rstrip().rstrip(",")

        # Count unclosed braces/brackets and close them
        opens = salvaged.count("{") - salvaged.count("}")
        arr_opens = salvaged.count("[") - salvaged.count("]")
        salvaged += "]" * max(arr_opens, 0) + "}" * max(opens, 0)

        result = json.loads(salvaged)
        logger.warning("[analyzer] JSON was truncated — salvaged %d sections", len(result))
        return result
    except Exception:
        pass

    # Nothing worked — raise so the caller uses the fallback
    raise json.JSONDecodeError("Could not parse or salvage JSON", text, 0)


def _fallback_analysis(state: WorkflowState) -> dict:
    """Return a minimal analysis dict so the workflow doesn't crash."""
    inputs = state["inputs"]
    return {
        "company_overview": f"Research for {inputs['company_name']} could not be fully completed due to an error.",
        "products_and_services": "Could not be determined — visit their website directly.",
        "target_customers": "Unknown",
        "business_signals": "Unknown",
        "risks_and_challenges": "Unknown",
        "suggested_discovery_questions": [
            "What are your current top priorities this quarter?",
            "What challenges are you facing that prompted you to look at solutions like ours?",
            "Who else is involved in decisions like this?",
        ],
        "suggested_outreach_strategy": f"I'd love to explore how we can support {inputs['company_name']} with {inputs['objective']}. Would you be open to a quick call?",
        "unknowns": ["Full research could not be completed due to a system error."],
        "sources": [inputs["website"]],
    }
