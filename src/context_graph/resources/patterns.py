"""Patterns resource for Context Graph API."""

from typing import TYPE_CHECKING, List, Literal, Optional

from ..models.patterns import Pattern, PatternDiscoveryRequest, PatternDiscoveryResult

if TYPE_CHECKING:
    from .._async_client import AsyncHTTPClient
    from .._sync_client import SyncHTTPClient


class SyncPatternsResource:
    """Synchronous patterns API resource."""

    def __init__(self, client: "SyncHTTPClient"):
        self._client = client

    def discover(
        self,
        *,
        min_sample_size: int = 5,
        confidence_threshold: float = 0.6,
        pattern_types: Optional[List[Literal["correlation", "sequence", "anomaly", "success_factor"]]] = None,
    ) -> PatternDiscoveryResult:
        """Discover patterns from decisions.

        Analyzes decision history to find correlations, sequences,
        anomalies, and success factors.

        Args:
            min_sample_size: Minimum decisions needed to consider a pattern (default: 5)
            confidence_threshold: Minimum confidence score for patterns (default: 0.6)
            pattern_types: Filter to specific pattern types

        Returns:
            PatternDiscoveryResult with discovered patterns and metadata
        """
        request = PatternDiscoveryRequest(
            min_sample_size=min_sample_size,
            confidence_threshold=confidence_threshold,
            pattern_types=pattern_types,
        )

        return self._client.request(
            "POST",
            "/api/patterns",
            json=request.model_dump(exclude_none=True),
            response_model=PatternDiscoveryResult,
        )

    def list(
        self,
        *,
        pattern_type: Optional[Literal["correlation", "sequence", "anomaly", "success_factor"]] = None,
        active_only: bool = True,
    ) -> List[Pattern]:
        """List discovered patterns.

        Args:
            pattern_type: Filter by pattern type
            active_only: Only return active patterns (default: True)

        Returns:
            List of Pattern objects
        """
        params = {"active": str(active_only).lower()}
        if pattern_type:
            params["type"] = pattern_type

        return self._client.request(
            "GET",
            "/api/patterns",
            params=params,
            response_model=List[Pattern],
        )


class AsyncPatternsResource:
    """Asynchronous patterns API resource."""

    def __init__(self, client: "AsyncHTTPClient"):
        self._client = client

    async def discover(
        self,
        *,
        min_sample_size: int = 5,
        confidence_threshold: float = 0.6,
        pattern_types: Optional[List[Literal["correlation", "sequence", "anomaly", "success_factor"]]] = None,
    ) -> PatternDiscoveryResult:
        """Discover patterns from decisions."""
        request = PatternDiscoveryRequest(
            min_sample_size=min_sample_size,
            confidence_threshold=confidence_threshold,
            pattern_types=pattern_types,
        )

        return await self._client.request(
            "POST",
            "/api/patterns",
            json=request.model_dump(exclude_none=True),
            response_model=PatternDiscoveryResult,
        )

    async def list(
        self,
        *,
        pattern_type: Optional[Literal["correlation", "sequence", "anomaly", "success_factor"]] = None,
        active_only: bool = True,
    ) -> List[Pattern]:
        """List discovered patterns."""
        params = {"active": str(active_only).lower()}
        if pattern_type:
            params["type"] = pattern_type

        return await self._client.request(
            "GET",
            "/api/patterns",
            params=params,
            response_model=List[Pattern],
        )
