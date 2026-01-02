"""Pytest fixtures for Context Graph SDK tests."""

import pytest
import respx
from httpx import Response

from context_graph import AsyncContextGraph, ContextGraph


@pytest.fixture
def api_key():
    """Test API key."""
    return "test-api-key-12345"


@pytest.fixture
def base_url():
    """Test base URL."""
    return "https://api.test.context-graph.com"


@pytest.fixture
def client(api_key, base_url):
    """Synchronous test client."""
    with ContextGraph(api_key=api_key, base_url=base_url) as cg:
        yield cg


@pytest.fixture
async def async_client(api_key, base_url):
    """Asynchronous test client."""
    async with AsyncContextGraph(api_key=api_key, base_url=base_url) as cg:
        yield cg


@pytest.fixture
def mock_decision():
    """Sample decision response."""
    return {
        "id": "123e4567-e89b-12d3-a456-426614174000",
        "agent_id": "test-agent",
        "timestamp": "2024-01-15T10:30:00Z",
        "action_taken": "Approved discount",
        "confidence": 0.85,
        "context_snapshot": {"customer": "enterprise"},
        "policies_evaluated": [],
        "outcome": None,
        "embedding": None,
        "created_at": "2024-01-15T10:30:00Z",
    }


@pytest.fixture
def mock_context():
    """Sample context response."""
    return {
        "id": "223e4567-e89b-12d3-a456-426614174001",
        "decision_id": "123e4567-e89b-12d3-a456-426614174000",
        "source": "SLACK",
        "content": "Customer mentioned competitor pricing",
        "metadata": {},
        "created_at": "2024-01-15T10:31:00Z",
    }


@pytest.fixture
def mock_override():
    """Sample override response."""
    return {
        "id": "323e4567-e89b-12d3-a456-426614174002",
        "original_decision_id": "123e4567-e89b-12d3-a456-426614174000",
        "correction": "Should have given 15% discount",
        "human_explanation": "First-time customers get lower discounts",
        "extracted_policy": "First-time enterprise customers receive maximum 15% discount",
        "created_by": "manager@company.com",
        "created_at": "2024-01-15T10:35:00Z",
    }


@pytest.fixture
def mock_search_response(mock_decision, mock_context):
    """Sample search response."""
    return {
        "query": "enterprise discount",
        "results": [
            {
                "decision": mock_decision,
                "similarity": 0.92,
                "contexts": [mock_context],
            }
        ],
        "count": 1,
    }


@pytest.fixture
def mock_api(base_url):
    """Mock API using respx."""
    with respx.mock(base_url=base_url, assert_all_called=False) as respx_mock:
        yield respx_mock
