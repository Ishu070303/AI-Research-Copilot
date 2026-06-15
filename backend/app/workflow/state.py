"""Shared LangGraph state passed between all nodes."""
from typing import Any, Optional
from typing_extensions import TypedDict


class ResearchInputs(TypedDict):
    company_name: str
    website: str
    objective: str


class WorkflowState(TypedDict):
    """Single source of truth flowing through the entire graph.

    Fields are intentionally Optional so partially-completed runs can be
    persisted and resumed from any checkpoint.
    """
    session_id: str
    inputs: ResearchInputs

    # planner output
    plan: Optional[list[str]]

    # researcher output — list of {focus_area, content} dicts
    raw_findings: Optional[list[dict[str, Any]]]

    # analyzer output — matches ReportSections keys
    analysis: Optional[dict[str, Any]]

    # quality_check output
    quality_feedback: Optional[str]
    quality_passed: Optional[bool]

    # how many times researcher has been retried
    retry_count: int

    # report_generator output — final structured report
    report: Optional[dict[str, Any]]

    # error log — each node appends {"node": ..., "error": ...}
    errors: list[dict[str, str]]

    # name of the node currently being executed
    current_step: str
