"""Search resource for Context Graph API."""

from typing import TYPE_CHECKING, Optional

from ..models.requests import SemanticSearchRequest
from ..models.search import SearchResponse, TextSearchResponse

if TYPE_CHECKING:
    from .._async_client import AsyncHTTPClient
    from .._sync_client import SyncHTTPClient


class SyncSearchResource:
    """Synchronous search API resource."""

    def __init__(self, client: "SyncHTTPClient"):
        self._client = client

    def semantic(
        self,
        query: str,
        *,
        agent_id: Optional[str] = None,
        limit: int = 10,
        threshold: float = 0.7,
    ) -> SearchResponse:
        """Perform semantic search for similar decisions.

        Args:
            query: Natural language search query
            agent_id: Filter results to specific agent
            limit: Maximum number of results
            threshold: Minimum similarity threshold (0.0 to 1.0)

        Returns:
            SearchResponse with ranked results
        """
        request = SemanticSearchRequest(
            query=query,
            agent_id=agent_id,
            limit=limit,
            threshold=threshold,
        )

        return self._client.request(
            "POST",
            "/api/search",
            json=request.model_dump(exclude_none=True),
            response_model=SearchResponse,
        )

    def text(
        self,
        query: str,
        *,
        agent_id: Optional[str] = None,
        limit: int = 10,
    ) -> TextSearchResponse:
        """Perform text search (fallback when semantic is unavailable).

        Args:
            query: Text search query
            agent_id: Filter results to specific agent
            limit: Maximum number of results

        Returns:
            TextSearchResponse with matching results
        """
        params = {"q": query, "limit": limit}
        if agent_id:
            params["agent_id"] = agent_id

        return self._client.request(
            "GET",
            "/api/search",
            params=params,
            response_model=TextSearchResponse,
        )


class AsyncSearchResource:
    """Asynchronous search API resource."""

    def __init__(self, client: "AsyncHTTPClient"):
        self._client = client

    async def semantic(
        self,
        query: str,
        *,
        agent_id: Optional[str] = None,
        limit: int = 10,
        threshold: float = 0.7,
    ) -> SearchResponse:
        """Perform semantic search for similar decisions (async)."""
        request = SemanticSearchRequest(
            query=query,
            agent_id=agent_id,
            limit=limit,
            threshold=threshold,
        )

        return await self._client.request(
            "POST",
            "/api/search",
            json=request.model_dump(exclude_none=True),
            response_model=SearchResponse,
        )

    async def text(
        self,
        query: str,
        *,
        agent_id: Optional[str] = None,
        limit: int = 10,
    ) -> TextSearchResponse:
        """Perform text search (fallback when semantic is unavailable) (async)."""
        params = {"q": query, "limit": limit}
        if agent_id:
            params["agent_id"] = agent_id

        return await self._client.request(
            "GET",
            "/api/search",
            params=params,
            response_model=TextSearchResponse,
        )
