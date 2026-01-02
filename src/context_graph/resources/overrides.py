"""Overrides resource for Context Graph API."""

from typing import TYPE_CHECKING, List, Optional

from ..models.overrides import Override, OverrideWithDecision
from ..models.requests import CreateOverrideRequest, ListOverridesParams

if TYPE_CHECKING:
    from .._async_client import AsyncHTTPClient
    from .._sync_client import SyncHTTPClient


class SyncOverridesResource:
    """Synchronous overrides API resource."""

    def __init__(self, client: "SyncHTTPClient"):
        self._client = client

    def create(
        self,
        original_decision_id: str,
        correction: str,
        human_explanation: str,
        *,
        created_by: Optional[str] = None,
    ) -> Override:
        """Record a human override/correction.

        The API will automatically attempt to extract a generalizable
        policy from the correction and explanation.

        Args:
            original_decision_id: UUID of the decision being corrected
            correction: The correct action that should have been taken
            human_explanation: Why the correction was needed
            created_by: Identifier of the person making the correction

        Returns:
            The created Override object with extracted_policy if successful
        """
        request = CreateOverrideRequest(
            original_decision_id=original_decision_id,
            correction=correction,
            human_explanation=human_explanation,
            created_by=created_by,
        )

        return self._client.request(
            "POST",
            "/api/overrides",
            json=request.model_dump(exclude_none=True),
            response_model=Override,
        )

    def list(
        self,
        *,
        limit: int = 50,
        policies_only: bool = False,
    ) -> List[OverrideWithDecision]:
        """List overrides with optional policy filtering.

        Args:
            limit: Maximum number of results
            policies_only: Only return overrides with extracted policies

        Returns:
            List of OverrideWithDecision objects
        """
        params = ListOverridesParams(limit=limit, policies_only=policies_only)
        params_dict = {k: v for k, v in params.model_dump().items() if v is not None}

        data = self._client.request(
            "GET",
            "/api/overrides",
            params=params_dict,
        )

        return [OverrideWithDecision.model_validate(d) for d in data]


class AsyncOverridesResource:
    """Asynchronous overrides API resource."""

    def __init__(self, client: "AsyncHTTPClient"):
        self._client = client

    async def create(
        self,
        original_decision_id: str,
        correction: str,
        human_explanation: str,
        *,
        created_by: Optional[str] = None,
    ) -> Override:
        """Record a human override/correction (async)."""
        request = CreateOverrideRequest(
            original_decision_id=original_decision_id,
            correction=correction,
            human_explanation=human_explanation,
            created_by=created_by,
        )

        return await self._client.request(
            "POST",
            "/api/overrides",
            json=request.model_dump(exclude_none=True),
            response_model=Override,
        )

    async def list(
        self,
        *,
        limit: int = 50,
        policies_only: bool = False,
    ) -> List[OverrideWithDecision]:
        """List overrides with optional policy filtering (async)."""
        params = ListOverridesParams(limit=limit, policies_only=policies_only)
        params_dict = {k: v for k, v in params.model_dump().items() if v is not None}

        data = await self._client.request(
            "GET",
            "/api/overrides",
            params=params_dict,
        )

        return [OverrideWithDecision.model_validate(d) for d in data]
