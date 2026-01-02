"""Goals resource for Context Graph API."""

from datetime import datetime
from typing import TYPE_CHECKING, Any, Dict, List, Literal, Optional

from ..models.goals import Goal, GoalCreate, SuccessMetric

if TYPE_CHECKING:
    from .._async_client import AsyncHTTPClient
    from .._sync_client import SyncHTTPClient


class SyncGoalsResource:
    """Synchronous goals API resource."""

    def __init__(self, client: "SyncHTTPClient"):
        self._client = client

    def create(
        self,
        name: str,
        priority: Literal["critical", "high", "medium", "low"],
        *,
        description: Optional[str] = None,
        target_date: Optional[datetime] = None,
        success_metrics: Optional[List[Dict[str, Any]]] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Goal:
        """Create a new organizational goal.

        Args:
            name: Name of the goal
            priority: Priority level ('critical', 'high', 'medium', 'low')
            description: Detailed description
            target_date: Target completion date
            success_metrics: List of metrics to measure success
            metadata: Additional metadata

        Returns:
            The created Goal object
        """
        # Convert dicts to SuccessMetric if needed
        metrics = []
        if success_metrics:
            for m in success_metrics:
                if isinstance(m, dict):
                    metrics.append(SuccessMetric(**m))
                else:
                    metrics.append(m)

        request = GoalCreate(
            name=name,
            priority=priority,
            description=description,
            target_date=target_date,
            success_metrics=metrics,
            metadata=metadata or {},
        )

        return self._client.request(
            "POST",
            "/api/goals",
            json=request.model_dump(exclude_none=True, mode="json"),
            response_model=Goal,
        )

    def list(
        self,
        *,
        status: Optional[Literal["active", "achieved", "abandoned"]] = None,
        priority: Optional[Literal["critical", "high", "medium", "low"]] = None,
    ) -> List[Goal]:
        """List organizational goals.

        Args:
            status: Filter by status
            priority: Filter by priority

        Returns:
            List of Goal objects
        """
        params = {}
        if status:
            params["status"] = status
        if priority:
            params["priority"] = priority

        return self._client.request(
            "GET",
            "/api/goals",
            params=params,
            response_model=List[Goal],
        )


class AsyncGoalsResource:
    """Asynchronous goals API resource."""

    def __init__(self, client: "AsyncHTTPClient"):
        self._client = client

    async def create(
        self,
        name: str,
        priority: Literal["critical", "high", "medium", "low"],
        *,
        description: Optional[str] = None,
        target_date: Optional[datetime] = None,
        success_metrics: Optional[List[Dict[str, Any]]] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Goal:
        """Create a new organizational goal."""
        metrics = []
        if success_metrics:
            for m in success_metrics:
                if isinstance(m, dict):
                    metrics.append(SuccessMetric(**m))
                else:
                    metrics.append(m)

        request = GoalCreate(
            name=name,
            priority=priority,
            description=description,
            target_date=target_date,
            success_metrics=metrics,
            metadata=metadata or {},
        )

        return await self._client.request(
            "POST",
            "/api/goals",
            json=request.model_dump(exclude_none=True, mode="json"),
            response_model=Goal,
        )

    async def list(
        self,
        *,
        status: Optional[Literal["active", "achieved", "abandoned"]] = None,
        priority: Optional[Literal["critical", "high", "medium", "low"]] = None,
    ) -> List[Goal]:
        """List organizational goals."""
        params = {}
        if status:
            params["status"] = status
        if priority:
            params["priority"] = priority

        return await self._client.request(
            "GET",
            "/api/goals",
            params=params,
            response_model=List[Goal],
        )
