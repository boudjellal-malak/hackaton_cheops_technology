"""Tests for the citation guard middleware."""

import json
from unittest.mock import patch

import pytest
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langchain_core.tools import tool

from ecr.agent.guard import citation_guard, count_corrections, collect_turn_passages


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
    "text": "| Sirocco S25 | ECR-V6T | 2 000 km | 0,50 mm | 20 N·m |",
}


@tool
def search_docs(query: str) -> str:
    """Mock search_docs tool."""
    return json.dumps({"found": True, "passages": [MOCK_PASSAGE]})


def test_wrong_number_triggers_correction():
    """Test that a wrong number triggers a [VERIFICATION] correction."""
    messages = [
        HumanMessage(content="Quel couple pour les bougies Sirocco ?"),
        AIMessage(content="", tool_calls=[{"name": "search_docs", "args": {"query": "bougies Sirocco"}, "id": "1"}]),
        ToolMessage(content=json.dumps({"found": True, "passages": [MOCK_PASSAGE]}), tool_call_id="1"),
        AIMessage(content="Le couple est de 22 N·m [S:3fa91c02]."),  # Wrong: should be 20
    ]
    
    state = {"messages": messages}
    result = citation_guard.after_model(state, None)
    
    assert result is not None
    assert "jump_to" in result
    assert result["jump_to"] == "model"
    assert len(result["messages"]) == 1
    assert "[VERIFICATION]" in result["messages"][0].content
    assert "22" in result["messages"][0].content


def test_no_citation_three_times_abstains():
    """Test that no citation three times leads to abstention."""
    messages = [
        HumanMessage(content="Quel couple pour les bougies Sirocco ?"),
        AIMessage(content="", tool_calls=[{"name": "search_docs", "args": {"query": "bougies Sirocco"}, "id": "1"}]),
        ToolMessage(content=json.dumps({"found": True, "passages": [MOCK_PASSAGE]}), tool_call_id="1"),
        AIMessage(content="Le couple est de 20 N·m."),  # No citation
    ]
    
    # First correction
    state = {"messages": messages}
    result = citation_guard.after_model(state, None)
    assert result is not None
    assert result["jump_to"] == "model"
    
    # Add correction and second answer (still no citation)
    messages.append(HumanMessage(content="[VERIFICATION] Ta réponse n'a aucune citation [S:id]."))
    messages.append(AIMessage(content="Le couple est de 20 N·m."))
    
    state = {"messages": messages}
    result = citation_guard.after_model(state, None)
    assert result is not None
    assert result["jump_to"] == "model"
    
    # Add second correction and third answer (still no citation)
    messages.append(HumanMessage(content="[VERIFICATION] Ta réponse n'a aucune citation [S:id]."))
    messages.append(AIMessage(content="Le couple est de 20 N·m."))
    
    state = {"messages": messages}
    result = citation_guard.after_model(state, None)
    assert result is not None
    assert result["jump_to"] == "end"
    assert "Je ne sais pas" in result["messages"][0].content


def test_greeting_passes_untouched():
    """Test that a greeting with no numbers passes untouched."""
    messages = [
        HumanMessage(content="Bonjour !"),
        AIMessage(content="Bonjour ! Comment puis-je vous aider ?"),
    ]
    
    state = {"messages": messages}
    result = citation_guard.after_model(state, None)
    
    assert result is None


def test_unknown_citation_id_triggers_correction():
    """Test that a cited id not returned by the tool triggers a correction."""
    messages = [
        HumanMessage(content="Quel couple pour les bougies Sirocco ?"),
        AIMessage(content="", tool_calls=[{"name": "search_docs", "args": {"query": "bougies Sirocco"}, "id": "1"}]),
        ToolMessage(content=json.dumps({"found": True, "passages": [MOCK_PASSAGE]}), tool_call_id="1"),
        AIMessage(content="Le couple est de 20 N·m [S:deadbeef]."),  # Wrong id
    ]
    
    state = {"messages": messages}
    result = citation_guard.after_model(state, None)
    
    assert result is not None
    assert result["jump_to"] == "model"
    assert "[VERIFICATION]" in result["messages"][0].content
    assert "deadbeef" in result["messages"][0].content


def test_guard_check_numbers_disabled():
    """Test that number checking can be disabled."""
    messages = [
        HumanMessage(content="Quel couple pour les bougies Sirocco ?"),
        AIMessage(content="", tool_calls=[{"name": "search_docs", "args": {"query": "bougies Sirocco"}, "id": "1"}]),
        ToolMessage(content=json.dumps({"found": True, "passages": [MOCK_PASSAGE]}), tool_call_id="1"),
        AIMessage(content="Le couple est de 22 N·m [S:3fa91c02]."),  # Wrong number
    ]
    
    state = {"messages": messages}
    
    # With guard_check_numbers=True (default), should trigger correction
    with patch("ecr.agent.guard.get_settings") as mock_settings:
        mock_settings.return_value.guard_check_numbers = True
        mock_settings.return_value.guard_max_retries = 2
        result = citation_guard.after_model(state, None)
        assert result is not None
    
    # With guard_check_numbers=False, should pass (no number check)
    with patch("ecr.agent.guard.get_settings") as mock_settings:
        mock_settings.return_value.guard_check_numbers = False
        mock_settings.return_value.guard_max_retries = 2
        result = citation_guard.after_model(state, None)
        assert result is None


def test_count_corrections():
    """Test counting corrections in a turn."""
    messages = [
        HumanMessage(content="Question ?"),
        AIMessage(content="Réponse 1"),
        HumanMessage(content="[VERIFICATION] Correction 1"),
        AIMessage(content="Réponse 2"),
        HumanMessage(content="[VERIFICATION] Correction 2"),
        AIMessage(content="Réponse 3"),
    ]
    
    count = count_corrections(messages)
    assert count == 2


def test_collect_turn_passages():
    """Test collecting passages from tool messages."""
    messages = [
        HumanMessage(content="Question ?"),
        AIMessage(content="", tool_calls=[{"name": "search_docs", "args": {}, "id": "1"}]),
        ToolMessage(content=json.dumps({"found": True, "passages": [MOCK_PASSAGE]}), tool_call_id="1"),
        AIMessage(content="Réponse [S:3fa91c02]"),
    ]
    
    passages = collect_turn_passages(messages)
    assert "3fa91c02" in passages
    assert passages["3fa91c02"]["text"] == MOCK_PASSAGE["text"]