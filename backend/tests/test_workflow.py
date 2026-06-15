"""Tests for workflow state transitions."""
import pytest
from unittest.mock import patch, MagicMock
from app.workflow.state import WorkflowState
from app.workflow.nodes.quality_check import should_retry_research
from app.db.repository import SessionRepository, WorkflowStepRepository


def _make_state(**kwargs) -> WorkflowState:
    base: WorkflowState = {
        "session_id": "test-session",
        "inputs": {"company_name": "Test Co", "website": "https://test.com", "objective": "Test"},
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
    base.update(kwargs)
    return base


class TestShouldRetryResearch:
    """Unit tests for the routing logic.

    retry_count is now incremented inside quality_check_node (not the routing
    function), so these tests drive the node directly and then check routing.
    """

    def test_routes_to_researcher_when_quality_low_and_retries_available(self):
        # quality_check_node increments retry_count when quality fails
        state = _make_state(quality_passed=False, retry_count=1)  # already incremented by node
        result = should_retry_research(state)
        assert result == "researcher"

    def test_routes_to_report_generator_when_quality_passes(self):
        state = _make_state(quality_passed=True, retry_count=0)
        result = should_retry_research(state)
        assert result == "report_generator"

    def test_routes_to_report_generator_when_max_retries_reached(self):
        # retry_count=3 means node already incremented past max (2)
        state = _make_state(quality_passed=False, retry_count=3)
        result = should_retry_research(state)
        assert result == "report_generator"

    def test_quality_check_node_increments_retry_count_on_failure(self):
        """quality_check_node must increment retry_count in returned state."""
        from unittest.mock import patch, MagicMock
        state = _make_state(quality_passed=None, retry_count=0)

        mock_response = MagicMock()
        mock_response.content = [MagicMock(text='{"passed": false, "score": 3, "feedback": "incomplete"}')]

        with patch("app.workflow.nodes.quality_check.Anthropic") as mock_anthropic:
            mock_instance = MagicMock()
            mock_anthropic.return_value = mock_instance
            mock_instance.messages.create.return_value = mock_response
            with patch("app.workflow.nodes.quality_check.get_api_key", return_value="test-key"):
                from app.workflow.nodes.quality_check import quality_check_node
                result = quality_check_node(state)

        assert result["retry_count"] == 1
        assert result["quality_passed"] is False

    def test_does_not_increment_when_passing(self):
        state = _make_state(quality_passed=True, retry_count=1)
        result = should_retry_research(state)
        assert result == "report_generator"
        assert state["retry_count"] == 1


class TestWorkflowTrigger:
    """Integration tests for workflow trigger endpoint."""

    def test_trigger_workflow_returns_200(self, client):
        create_resp = client.post("/sessions", json={
            "company_name": "Test Company",
            "website": "https://test.example.com",
            "objective": "Sell them something",
        })
        session_id = create_resp.json()["id"]

        with patch("app.api.routes.workflow._run_in_background"):
            response = client.post(f"/sessions/{session_id}/run")
            assert response.status_code == 200
            data = response.json()
            assert data["session_id"] == session_id
            assert "started" in data["message"].lower() or "running" in data["message"].lower()

    def test_trigger_nonexistent_session_returns_404(self, client):
        response = client.post("/sessions/fake-id-999/run")
        assert response.status_code == 404

    def test_progress_endpoint_returns_steps(self, client, db):
        create_resp = client.post("/sessions", json={
            "company_name": "Progress Co",
            "website": "https://progress.example.com",
            "objective": "Test progress tracking",
        })
        session_id = create_resp.json()["id"]

        # Manually create some steps
        step_repo = WorkflowStepRepository(db)
        step_repo.upsert_step(session_id, "planner", "completed", output={"focus_areas": []})
        step_repo.upsert_step(session_id, "researcher", "running")

        response = client.get(f"/sessions/{session_id}/progress")
        assert response.status_code == 200
        data = response.json()
        assert data["session_id"] == session_id
        assert len(data["steps"]) == 2
        step_names = [s["step_name"] for s in data["steps"]]
        assert "planner" in step_names
        assert "researcher" in step_names
