"""Tests for session CRUD endpoints."""
import pytest


def test_create_session(client):
    """POST /sessions creates a session and returns 201."""
    response = client.post("/sessions", json={
        "company_name": "Acme Corp",
        "website": "https://acme.example.com",
        "objective": "Pitch our HR SaaS product",
    })
    assert response.status_code == 201
    data = response.json()
    assert data["company_name"] == "Acme Corp"
    assert data["status"] == "pending"
    assert "id" in data


def test_create_session_empty_name_fails(client):
    """POST /sessions with blank company_name should fail validation."""
    response = client.post("/sessions", json={
        "company_name": "   ",
        "website": "https://acme.example.com",
        "objective": "Test",
    })
    assert response.status_code == 422


def test_list_sessions_empty(client):
    """GET /sessions returns empty list when no sessions exist."""
    response = client.get("/sessions")
    assert response.status_code == 200
    data = response.json()
    assert data["sessions"] == []
    assert data["total"] == 0


def test_list_sessions(client):
    """GET /sessions returns all created sessions."""
    client.post("/sessions", json={
        "company_name": "Alpha Inc",
        "website": "https://alpha.example.com",
        "objective": "Demo our product",
    })
    client.post("/sessions", json={
        "company_name": "Beta LLC",
        "website": "https://beta.example.com",
        "objective": "Follow-up call",
    })
    response = client.get("/sessions")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 2


def test_get_session(client):
    """GET /sessions/{id} returns the created session."""
    create_resp = client.post("/sessions", json={
        "company_name": "Gamma Co",
        "website": "https://gamma.example.com",
        "objective": "Discovery call",
    })
    session_id = create_resp.json()["id"]

    response = client.get(f"/sessions/{session_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == session_id
    assert data["company_name"] == "Gamma Co"


def test_get_session_not_found(client):
    """GET /sessions/{id} returns 404 for non-existent session."""
    response = client.get("/sessions/nonexistent-id-12345")
    assert response.status_code == 404
    assert response.json()["error"] == "session_not_found"
