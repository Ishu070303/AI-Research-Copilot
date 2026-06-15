"""Tests for the follow-up chat endpoints."""
import pytest
from unittest.mock import patch


class TestChatEndpoints:
    """Tests for POST /sessions/{id}/chat and GET /sessions/{id}/chat."""

    def _create_session(self, client) -> str:
        resp = client.post("/sessions", json={
            "company_name": "Chat Test Corp",
            "website": "https://chattest.example.com",
            "objective": "Test chat feature",
        })
        return resp.json()["id"]

    def test_chat_history_empty(self, client):
        """GET /sessions/{id}/chat returns empty list for new session."""
        session_id = self._create_session(client)
        response = client.get(f"/sessions/{session_id}/chat")
        assert response.status_code == 200
        data = response.json()
        assert data["session_id"] == session_id
        assert data["messages"] == []

    def test_chat_history_not_found(self, client):
        """GET /sessions/bad-id/chat returns 404."""
        response = client.get("/sessions/nonexistent-session/chat")
        assert response.status_code == 404

    def test_send_message(self, client):
        """POST /sessions/{id}/chat calls LLM and returns assistant message."""
        session_id = self._create_session(client)

        with patch("app.services.chat_service.Anthropic") as mock_anthropic:
            mock_instance = MagicMock()
            mock_anthropic.return_value = mock_instance
            mock_response = MagicMock()
            mock_response.content = [MagicMock(text="This is the assistant reply.")]
            mock_instance.messages.create.return_value = mock_response

            response = client.post(f"/sessions/{session_id}/chat", json={
                "content": "What do you know about this company?",
            })
            assert response.status_code == 200
            data = response.json()
            assert data["role"] == "assistant"
            assert data["session_id"] == session_id
            assert len(data["content"]) > 0

    def test_chat_history_grows(self, client):
        """GET /sessions/{id}/chat returns all messages after send."""
        session_id = self._create_session(client)

        with patch("app.services.chat_service.Anthropic") as mock_anthropic:
            mock_instance = MagicMock()
            mock_anthropic.return_value = mock_instance
            mock_response = MagicMock()
            mock_response.content = [MagicMock(text="Reply 1")]
            mock_instance.messages.create.return_value = mock_response
            client.post(f"/sessions/{session_id}/chat", json={"content": "Question 1"})

            mock_response.content = [MagicMock(text="Reply 2")]
            client.post(f"/sessions/{session_id}/chat", json={"content": "Question 2"})

        history_resp = client.get(f"/sessions/{session_id}/chat")
        assert history_resp.status_code == 200
        messages = history_resp.json()["messages"]
        # 2 user + 2 assistant = 4 messages
        assert len(messages) == 4
        roles = [m["role"] for m in messages]
        assert roles == ["user", "assistant", "user", "assistant"]

    def test_send_message_session_not_found(self, client):
        """POST /sessions/bad-id/chat returns 404."""
        response = client.post("/sessions/fake-id/chat", json={"content": "Hello"})
        assert response.status_code == 404


# Make MagicMock available without explicit import in test file
from unittest.mock import MagicMock  # noqa: E402 — needed for patched mock assertions
