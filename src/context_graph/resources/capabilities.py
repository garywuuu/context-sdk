"""Capabilities resource for Context Graph API."""

from typing import TYPE_CHECKING, Any, Dict, List, Literal, Optional

from ..models.capabilities import Capability, CapabilityCreate

if TYPE_CHECKING:
    from .._async_client import AsyncHTTPClient
    from .._sync_client import SyncHTTPClient


class SyncCapabilitiesResource:
    """Synchronous capabilities API resource."""

    def __init__(self, client: "SyncHTTPClient"):
        self._client = client

    def create(
        self,
        name: str,
        strength: Literal["strong", "moderate", "weak", "none"],
        *,
        description: Optional[str] = None,
        category: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Capability:
        """Create a new organizational capability.

        Args:
            name: Name of the capability
            strength: How strong this capability is ('strong', 'moderate', 'weak', 'none')
            description: Detailed description
            category: Category (e.g., 'product', 'service', 'technical')
            metadata: Additional metadata

        Returns:
            The created Capability object
        """
        request = CapabilityCreate(
            name=name,
            strength=strength,
            description=description,
            category=category,
            metadata=metadata or {},
        )

        return self._client.request(
            "POST",
            "/api/capabilities",
            json=request.model_dump(exclude_none=True),
            response_model=Capability,
        )

    def list(
        self,
        *,
        category: Optional[str] = None,
    ) -> List[Capability]:
        """List organizational capabilities.

        Args:
            category: Filter by category

        Returns:
            List of Capability objects
        """
        params = {}
        if category:
            params["category"] = category

        return self._client.request(
            "GET",
            "/api/capabilities",
            params=params,
            response_model=List[Capability],
        )


class AsyncCapabilitiesResource:
    """Asynchronous capabilities API resource."""

    def __init__(self, client: "AsyncHTTPClient"):
        self._client = client

    async def create(
        self,
        name: str,
        strength: Literal["strong", "moderate", "weak", "none"],
        *,
        description: Optional[str] = None,
        category: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Capability:
        """Create a new organizational capability."""
        request = CapabilityCreate(
            name=name,
            strength=strength,
            description=description,
            category=category,
            metadata=metadata or {},
        )

        return await self._client.request(
            "POST",
            "/api/capabilities",
            json=request.model_dump(exclude_none=True),
            response_model=Capability,
        )

    async def list(
        self,
        *,
        category: Optional[str] = None,
    ) -> List[Capability]:
        """List organizational capabilities."""
        params = {}
        if category:
            params["category"] = category

        return await self._client.request(
            "GET",
            "/api/capabilities",
            params=params,
            response_model=List[Capability],
        )
