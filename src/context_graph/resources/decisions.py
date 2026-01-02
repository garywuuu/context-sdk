"""Decisions resource for Context Graph API."""

from typing import TYPE_CHECKING, Any, Dict, List, Optional, Union

from ..models.contexts import Context, ContextSource
from ..models.decisions import Decision, DecisionSource, DecisionWithRelations, PolicyEvaluation
from ..models.requests import AddContextRequest, CreateDecisionRequest, ListDecisionsParams

if TYPE_CHECKING:
    from .._async_client import AsyncHTTPClient
    from .._sync_client import SyncHTTPClient


class SyncDecisionsResource:
    """Synchronous decisions API resource."""

    def __init__(self, client: "SyncHTTPClient"):
        self._client = client

    def create(
        self,
        agent_id: str,
        action_taken: str,
        confidence: float,
        *,
        context_snapshot: Optional[Dict[str, Any]] = None,
        policies_evaluated: Optional[List[Dict[str, Any]]] = None,
        outcome: Optional[str] = None,
        reasoning: Optional[str] = None,
        sources: Optional[List[Dict[str, Any]]] = None,
    ) -> Decision:
        """Create a new decision.

        Args:
            agent_id: Identifier for the agent making the decision
            action_taken: Description of the action taken
            confidence: Confidence score (0.0 to 1.0)
            context_snapshot: Contextual data at time of decision
            policies_evaluated: List of policy evaluations
            outcome: Outcome of the decision if known
            reasoning: WHY the decision was made (decision trace)
            sources: List of weighted sources that informed this decision

        Returns:
            The created Decision object
        """
        # Convert dicts to PolicyEvaluation if needed
        policies = []
        if policies_evaluated:
            for p in policies_evaluated:
                if isinstance(p, dict):
                    policies.append(PolicyEvaluation(**p))
                else:
                    policies.append(p)

        # Convert dicts to DecisionSource if needed
        source_list = []
        if sources:
            for s in sources:
                if isinstance(s, dict):
                    source_list.append(DecisionSource(**s))
                else:
                    source_list.append(s)

        request = CreateDecisionRequest(
            agent_id=agent_id,
            action_taken=action_taken,
            confidence=confidence,
            context_snapshot=context_snapshot or {},
            policies_evaluated=policies,
            outcome=outcome,
            reasoning=reasoning,
            sources=source_list,
        )

        return self._client.request(
            "POST",
            "/api/decisions",
            json=request.model_dump(exclude_none=True, mode="json"),
            response_model=Decision,
        )

    def list(
        self,
        *,
        agent_id: Optional[str] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> List[Decision]:
        """List decisions with optional filtering.

        Args:
            agent_id: Filter by agent ID
            limit: Maximum number of results (1-100)
            offset: Pagination offset

        Returns:
            List of Decision objects
        """
        params = ListDecisionsParams(
            agent_id=agent_id,
            limit=limit,
            offset=offset,
        )

        # Filter out None values
        params_dict = {k: v for k, v in params.model_dump().items() if v is not None}

        data = self._client.request(
            "GET",
            "/api/decisions",
            params=params_dict,
        )

        return [Decision.model_validate(d) for d in data]

    def get(self, decision_id: str) -> DecisionWithRelations:
        """Get a single decision with its contexts and overrides.

        Args:
            decision_id: UUID of the decision

        Returns:
            DecisionWithRelations object
        """
        return self._client.request(
            "GET",
            f"/api/decisions/{decision_id}",
            response_model=DecisionWithRelations,
        )

    def add_context(
        self,
        decision_id: str,
        source: Union[ContextSource, str],
        content: str,
        *,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Context:
        """Add context to a decision.

        Args:
            decision_id: UUID of the decision
            source: Source of the context (CRM, EMAIL, SLACK, etc.)
            content: Context content
            metadata: Additional metadata

        Returns:
            The created Context object
        """
        request = AddContextRequest(
            source=source,
            content=content,
            metadata=metadata or {},
        )

        return self._client.request(
            "POST",
            f"/api/decisions/{decision_id}/context",
            json=request.model_dump(exclude_none=True, mode="json"),
            response_model=Context,
        )


class AsyncDecisionsResource:
    """Asynchronous decisions API resource."""

    def __init__(self, client: "AsyncHTTPClient"):
        self._client = client

    async def create(
        self,
        agent_id: str,
        action_taken: str,
        confidence: float,
        *,
        context_snapshot: Optional[Dict[str, Any]] = None,
        policies_evaluated: Optional[List[Dict[str, Any]]] = None,
        outcome: Optional[str] = None,
    ) -> Decision:
        """Create a new decision (async)."""
        policies = []
        if policies_evaluated:
            for p in policies_evaluated:
                if isinstance(p, dict):
                    policies.append(PolicyEvaluation(**p))
                else:
                    policies.append(p)

        request = CreateDecisionRequest(
            agent_id=agent_id,
            action_taken=action_taken,
            confidence=confidence,
            context_snapshot=context_snapshot or {},
            policies_evaluated=policies,
            outcome=outcome,
        )

        return await self._client.request(
            "POST",
            "/api/decisions",
            json=request.model_dump(exclude_none=True, mode="json"),
            response_model=Decision,
        )

    async def list(
        self,
        *,
        agent_id: Optional[str] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> List[Decision]:
        """List decisions with optional filtering (async)."""
        params = ListDecisionsParams(
            agent_id=agent_id,
            limit=limit,
            offset=offset,
        )

        params_dict = {k: v for k, v in params.model_dump().items() if v is not None}

        data = await self._client.request(
            "GET",
            "/api/decisions",
            params=params_dict,
        )

        return [Decision.model_validate(d) for d in data]

    async def get(self, decision_id: str) -> DecisionWithRelations:
        """Get a single decision with its contexts and overrides (async)."""
        return await self._client.request(
            "GET",
            f"/api/decisions/{decision_id}",
            response_model=DecisionWithRelations,
        )

    async def add_context(
        self,
        decision_id: str,
        source: Union[ContextSource, str],
        content: str,
        *,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Context:
        """Add context to a decision (async)."""
        request = AddContextRequest(
            source=source,
            content=content,
            metadata=metadata or {},
        )

        return await self._client.request(
            "POST",
            f"/api/decisions/{decision_id}/context",
            json=request.model_dump(exclude_none=True, mode="json"),
            response_model=Context,
        )
