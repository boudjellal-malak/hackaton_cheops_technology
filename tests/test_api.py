"""Tests for the FastAPI application."""

import json
from unittest.mock import AsyncMock, patch

import pytest
from fastapi.testclient import TestClient
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from ecr.api.main import app
from ecr.schemas import ChatRequest, ChatResponse


# Mock passage for testing
MOCK_PASSAGE = {
    "id": "3fa91c02",
    "doc_id": "abc123",
    "ref": "FT-IGN-010",
    "title": "Remplacement des bougies",
    "file": "FT-IGN-010.md",
    "doc_type": "official",
    "authority": 4,
    "revision": "A",
    "date": "2025-09-19",
    "vehicles": ["Sirocco S25"],
    "warning": None,
    "score": 0.85,
    "text": "[FT-IGN-010.md | Remplacement des bougies]\n| Sirocco S25 | ECR-V6T | 2 000 km | 0,50 mm | 20 N·m |",
}


@pytest.fixture
def client():
    """Create a test client with mocked agent."""
    with TestClient(app) as client:
        yield client


def test_health(client):
    """Test /health endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "memory" in data
    assert "llm" in data


def test_chat_with_citations(client):
    """Test /chat endpoint with a proper answer and citations."""
    # Mock agent that returns a proper answer with citations
    mock_agent = AsyncMock()
    mock_agent.ainvoke.return_value = {
        "messages": [
            HumanMessage(content="Quel couple pour les bougies Sirocco ?"),
            AIMessage(content="", tool_calls=[{"name": "search_docs", "args": {"query": "bougies Sirocco"}, "id": "1"}]),
            ToolMessage(content=json.dumps({"found": True, "passages": [MOCK_PASSAGE]}), tool_call_id="1"),
            AIMessage(content="Le couple est de 20 N·m [S:3fa91c02]."),
        ]
    }
    
    with patch.object(app.state, "agent", mock_agent):
        response = client.post(
            "/chat",
            json={"message": "Quel couple pour les bougies Sirocco ?", "thread_id": "test1"},
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["answer"] == "Le couple est de 20 N·m [S:3fa91c02]."
        assert len(data["citations"]) == 1
        assert data["citations"][0]["id"] == "3fa91c02"
        assert data["citations"][0]["doc_ref"] == "FT-IGN-010"
        assert data["confidence"] == "high"
        assert data["abstained"] is False


def test_chat_abstained(client):
    """Test /chat endpoint with an abstained answer."""
    # Mock agent that abstains
    mock_agent = AsyncMock()
    mock_agent.ainvoke.return_value = {
        "messages": [
            HumanMessage(content="Quelle est la recette de la tarte aux pommes ?"),
            AIMessage(content="Je ne sais pas. La documentation ECR ne contient pas cette information."),
        ]
    }
    
    with patch.object(app.state, "agent", mock_agent):
        response = client.post(
            "/chat",
            json={"message": "Quelle est la recette de la tarte aux pommes ?", "thread_id": "test2"},
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "Je ne sais pas" in data["answer"]
        assert data["abstained"] is True
        assert data["confidence"] == "low"
        assert len(data["citations"]) == 0


def test_chat_with_corrections(client):
    """Test /chat endpoint with guard corrections (medium confidence)."""
    # Mock agent that needed corrections
    mock_agent = AsyncMock()
    mock_agent.ainvoke.return_value = {
        "messages": [
            HumanMessage(content="Quel couple pour les bougies Sirocco ?"),
            AIMessage(content="", tool_calls=[{"name": "search_docs", "args": {"query": "bougies Sirocco"}, "id": "1"}]),
            ToolMessage(content=json.dumps({"found": True, "passages": [MOCK_PASSAGE]}), tool_call_id="1"),
            AIMessage(content="Le couple est de 22 N·m [S:3fa91c02]."),  # Wrong number
            HumanMessage(content="[VERIFICATION] Ces valeurs n'apparaissent pas dans les passages cités : ['22']. Recopie exactement les valeurs des passages, ou supprime la phrase."),
            AIMessage(content="Le couple est de 20 N·m [S:3fa91c02]."),  # Corrected
        ]
    }
    
    with patch.object(app.state, "agent", mock_agent):
        response = client.post(
            "/chat",
            json={"message": "Quel couple pour les bougies Sirocco ?", "thread_id": "test3"},
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["confidence"] == "medium"
        assert data["abstained"] is False


def test_ingest_unauthorized(client):
    """Test /ingest endpoint without token."""
    response = client.post("/ingest")
    assert response.status_code == 401


def test_files_not_found(client):
    """Test /files endpoint with non-existent doc_id."""
    response = client.get("/files/nonexistent123")
    assert response.status_code == 404