"""LangGraph graph definition and compilation.

Graph topology:
  planner → researcher → analyzer → quality_check
                ↑                         │
                └── (retry if low quality)┘
                                          │
                                    report_generator → END
"""
import logging
from langgraph.graph import StateGraph, END
from app.workflow.state import WorkflowState
from app.workflow.nodes.planner import planner_node
from app.workflow.nodes.researcher import researcher_node
from app.workflow.nodes.analyzer import analyzer_node
from app.workflow.nodes.quality_check import quality_check_node, should_retry_research
from app.workflow.nodes.report_generator import report_generator_node

logger = logging.getLogger(__name__)


def build_graph() -> StateGraph:
    """Construct and compile the research workflow graph."""
    graph = StateGraph(WorkflowState)

    # Register all nodes
    graph.add_node("planner", planner_node)
    graph.add_node("researcher", researcher_node)
    graph.add_node("analyzer", analyzer_node)
    graph.add_node("quality_check", quality_check_node)
    graph.add_node("report_generator", report_generator_node)

    # Linear edges
    graph.set_entry_point("planner")
    graph.add_edge("planner", "researcher")
    graph.add_edge("researcher", "analyzer")
    graph.add_edge("analyzer", "quality_check")

    # Conditional edge: quality_check → researcher (retry) OR report_generator
    graph.add_conditional_edges(
        "quality_check",
        should_retry_research,
        {
            "researcher": "researcher",
            "report_generator": "report_generator",
        },
    )

    graph.add_edge("report_generator", END)

    return graph.compile()


# Module-level compiled graph (singleton, thread-safe to invoke concurrently)
compiled_graph = build_graph()

# Config passed to every graph.stream() / graph.invoke() call.
# With max_researcher_retries=2, the worst-case node sequence is:
#   planner(1) + [researcher+analyzer+quality_check](3) × 3 + report_generator(1) = 11 nodes
# Setting 20 gives comfortable headroom without risking infinite loops.
GRAPH_RUN_CONFIG = {"recursion_limit": 20}
