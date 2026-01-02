"""Tests for the main ContextGraph client."""

import pytest

from context_graph import ContextGraph, AsyncContextGraph
from context_graph.exceptions import ValidationError


class TestClientInitialization:
    """Tests for client initialization."""

    def test_init_with_api_key(self):
        """Client initializes with explicit API key."""
        client = ContextGraph(api_key="test-key")
        assert client._http.api_key == "test-key"
        client.close()

    def test_init_without_api_key_raises(self):
        """Client raises error when no API key provided."""
        with pytest.raises(ValueError, match="API key required"):
            ContextGraph()

    def test_init_with_custom_base_url(self):
        """Client uses custom base URL."""
        client = ContextGraph(api_key="test-key", base_url="https://custom.api.com")
        assert client._http.base_url == "https://custom.api.com"
        client.close()

    def test_context_manager(self):
        """Client works as context manager."""
        with ContextGraph(api_key="test-key") as client:
            assert client._http._client is None  # Lazy initialization
        # Client should be closed after context

    def test_has_resources(self):
        """Client has all resource attributes."""
        with ContextGraph(api_key="test-key") as client:
            assert hasattr(client, "decisions")
            assert hasattr(client, "overrides")
            assert hasattr(client, "search")


class TestAsyncClientInitialization:
    """Tests for async client initialization."""

    def test_async_init_with_api_key(self):
        """Async client initializes with explicit API key."""
        client = AsyncContextGraph(api_key="test-key")
        assert client._http.api_key == "test-key"

    @pytest.mark.asyncio
    async def test_async_context_manager(self):
        """Async client works as async context manager."""
        async with AsyncContextGraph(api_key="test-key") as client:
            assert hasattr(client, "decisions")
