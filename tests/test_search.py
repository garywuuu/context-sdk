"""Tests for search resource."""

import pytest
from httpx import Response

from context_graph import SearchResponse, TextSearchResponse


class TestSemanticSearch:
    """Tests for semantic search."""

    def test_semantic_search(self, client, mock_api, mock_search_response):
        """Perform semantic search successfully."""
        mock_api.post("/api/search").mock(
            return_value=Response(200, json=mock_search_response)
        )

        response = client.search.semantic("enterprise discount")

        assert isinstance(response, SearchResponse)
        assert response.query == "enterprise discount"
        assert len(response.results) == 1
        assert response.results[0].similarity == 0.92

    def test_semantic_search_with_filters(self, client, mock_api, mock_search_response):
        """Semantic search with agent filter and threshold."""
        mock_api.post("/api/search").mock(
            return_value=Response(200, json=mock_search_response)
        )

        response = client.search.semantic(
            "enterprise discount",
            agent_id="test-agent",
            limit=5,
            threshold=0.8,
        )

        assert isinstance(response, SearchResponse)


class TestTextSearch:
    """Tests for text search fallback."""

    def test_text_search(self, client, mock_api, mock_decision):
        """Perform text search successfully."""
        text_response = {
            "query": "discount",
            "results": [mock_decision],
            "count": 1,
        }
        mock_api.get("/api/search").mock(
            return_value=Response(200, json=text_response)
        )

        response = client.search.text("discount")

        assert isinstance(response, TextSearchResponse)
        assert response.count == 1


class TestAsyncSearch:
    """Tests for async search operations."""

    @pytest.mark.asyncio
    async def test_async_semantic_search(
        self, async_client, mock_api, mock_search_response
    ):
        """Perform semantic search asynchronously."""
        mock_api.post("/api/search").mock(
            return_value=Response(200, json=mock_search_response)
        )

        response = await async_client.search.semantic("enterprise discount")

        assert isinstance(response, SearchResponse)
        assert len(response.results) == 1
