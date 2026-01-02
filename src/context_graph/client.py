"""Main Context Graph client classes."""

from typing import Callable, Optional

from ._async_client import AsyncHTTPClient
from ._sync_client import SyncHTTPClient
from .decorators import create_decision_decorator
from .resources.decisions import AsyncDecisionsResource, SyncDecisionsResource
from .resources.overrides import AsyncOverridesResource, SyncOverridesResource
from .resources.search import AsyncSearchResource, SyncSearchResource
from .resources.capabilities import AsyncCapabilitiesResource, SyncCapabilitiesResource
from .resources.goals import AsyncGoalsResource, SyncGoalsResource
from .resources.patterns import AsyncPatternsResource, SyncPatternsResource


class ContextGraph:
    """Synchronous Context Graph API client.

    Example:
        ```python
        from context_graph import ContextGraph

        cg = ContextGraph(api_key="...")

        # Create a decision
        decision = cg.decisions.create(
            agent_id="sales-agent",
            action_taken="Approved 20% discount",
            confidence=0.85,
            context_snapshot={"customer": "enterprise", "value": 500000}
        )

        # Search for precedent
        results = cg.search.semantic("enterprise customer discount")
        ```

    The client can also be used as a context manager:
        ```python
        with ContextGraph(api_key="...") as cg:
            decision = cg.decisions.create(...)
        ```
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        timeout: float = 30.0,
        max_retries: int = 3,
    ):
        """Initialize the Context Graph client.

        Args:
            api_key: Context Graph API key (or set CONTEXT_GRAPH_API_KEY env var)
            base_url: API base URL (or set CONTEXT_GRAPH_BASE_URL env var)
            timeout: Request timeout in seconds
            max_retries: Maximum retry attempts for failed requests
        """
        self._http = SyncHTTPClient(
            api_key=api_key,
            base_url=base_url,
            timeout=timeout,
            max_retries=max_retries,
        )

        # Initialize resources
        self.decisions = SyncDecisionsResource(self._http)
        self.overrides = SyncOverridesResource(self._http)
        self.search = SyncSearchResource(self._http)
        self.capabilities = SyncCapabilitiesResource(self._http)
        self.goals = SyncGoalsResource(self._http)
        self.patterns = SyncPatternsResource(self._http)

    def close(self) -> None:
        """Close the HTTP client and release resources."""
        self._http.close()

    def __enter__(self) -> "ContextGraph":
        return self

    def __exit__(self, *args: object) -> None:
        self.close()

    def decision(
        self,
        agent_id: str,
        *,
        capture_args: bool = True,
        capture_return: bool = True,
    ) -> Callable:
        """Decorator for automatic decision logging.

        Args:
            agent_id: Identifier for the agent
            capture_args: Include function arguments in context_snapshot
            capture_return: Include return value in outcome

        Example:
            ```python
            @cg.decision(agent_id="sales-agent")
            def approve_discount(customer, amount):
                # Decision logic here
                return {"approved": True, "discount": amount}
            ```

        The decorated function can also return special keys to customize
        the logged decision:
            ```python
            return {
                "__action": "Custom action description",
                "__confidence": 0.85,
                "result": "actual return value"
            }
            ```
        """
        return create_decision_decorator(
            self,
            agent_id=agent_id,
            capture_args=capture_args,
            capture_return=capture_return,
        )


class AsyncContextGraph:
    """Asynchronous Context Graph API client.

    Example:
        ```python
        from context_graph import AsyncContextGraph

        async with AsyncContextGraph(api_key="...") as cg:
            decision = await cg.decisions.create(
                agent_id="sales-agent",
                action_taken="Approved 20% discount",
                confidence=0.85,
            )
        ```
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        timeout: float = 30.0,
        max_retries: int = 3,
    ):
        """Initialize the async Context Graph client.

        Args:
            api_key: Context Graph API key (or set CONTEXT_GRAPH_API_KEY env var)
            base_url: API base URL (or set CONTEXT_GRAPH_BASE_URL env var)
            timeout: Request timeout in seconds
            max_retries: Maximum retry attempts for failed requests
        """
        self._http = AsyncHTTPClient(
            api_key=api_key,
            base_url=base_url,
            timeout=timeout,
            max_retries=max_retries,
        )

        # Initialize resources
        self.decisions = AsyncDecisionsResource(self._http)
        self.overrides = AsyncOverridesResource(self._http)
        self.search = AsyncSearchResource(self._http)
        self.capabilities = AsyncCapabilitiesResource(self._http)
        self.goals = AsyncGoalsResource(self._http)
        self.patterns = AsyncPatternsResource(self._http)

    async def close(self) -> None:
        """Close the HTTP client and release resources."""
        await self._http.close()

    async def __aenter__(self) -> "AsyncContextGraph":
        return self

    async def __aexit__(self, *args: object) -> None:
        await self.close()

    def decision(
        self,
        agent_id: str,
        *,
        capture_args: bool = True,
        capture_return: bool = True,
    ) -> Callable:
        """Decorator for automatic decision logging (async functions)."""
        return create_decision_decorator(
            self,
            agent_id=agent_id,
            capture_args=capture_args,
            capture_return=capture_return,
            is_async=True,
        )
