"""Tests for decisions resource."""

import pytest
from httpx import Response

from context_graph import Decision, NotFoundError, ValidationError


class TestDecisionsCreate:
    """Tests for creating decisions."""

    def test_create_decision(self, client, mock_api, mock_decision):
        """Create a decision successfully."""
        mock_api.post("/api/decisions").mock(
            return_value=Response(201, json=mock_decision)
        )

        decision = client.decisions.create(
            agent_id="test-agent",
            action_taken="Approved discount",
            confidence=0.85,
            context_snapshot={"customer": "enterprise"},
        )

        assert isinstance(decision, Decision)
        assert decision.id == mock_decision["id"]
        assert decision.agent_id == "test-agent"
        assert decision.confidence == 0.85

    def test_create_decision_with_policies(self, client, mock_api, mock_decision):
        """Create a decision with policy evaluations."""
        mock_api.post("/api/decisions").mock(
            return_value=Response(201, json=mock_decision)
        )

        decision = client.decisions.create(
            agent_id="test-agent",
            action_taken="Approved discount",
            confidence=0.85,
            policies_evaluated=[
                {
                    "policy_id": "max-discount",
                    "policy_name": "Max Discount Policy",
                    "passed": True,
                    "details": "20% < 25% limit",
                }
            ],
        )

        assert isinstance(decision, Decision)

    def test_create_decision_validation_error(self, client, mock_api):
        """Handle validation error from API."""
        mock_api.post("/api/decisions").mock(
            return_value=Response(400, json={"error": "Missing required fields"})
        )

        with pytest.raises(ValidationError, match="Missing required fields"):
            client.decisions.create(
                agent_id="",
                action_taken="",
                confidence=0.5,
            )


class TestDecisionsList:
    """Tests for listing decisions."""

    def test_list_decisions(self, client, mock_api, mock_decision):
        """List decisions successfully."""
        mock_api.get("/api/decisions").mock(
            return_value=Response(200, json=[mock_decision])
        )

        decisions = client.decisions.list()

        assert len(decisions) == 1
        assert isinstance(decisions[0], Decision)

    def test_list_decisions_with_filter(self, client, mock_api, mock_decision):
        """List decisions with agent filter."""
        mock_api.get("/api/decisions").mock(
            return_value=Response(200, json=[mock_decision])
        )

        decisions = client.decisions.list(agent_id="test-agent", limit=10)

        assert len(decisions) == 1


class TestDecisionsGet:
    """Tests for getting a single decision."""

    def test_get_decision(self, client, mock_api, mock_decision):
        """Get a decision by ID."""
        decision_with_relations = {
            **mock_decision,
            "contexts": [],
            "overrides": [],
        }
        mock_api.get("/api/decisions/123").mock(
            return_value=Response(200, json=decision_with_relations)
        )

        decision = client.decisions.get("123")

        assert decision.id == mock_decision["id"]
        assert decision.contexts == []
        assert decision.overrides == []

    def test_get_decision_not_found(self, client, mock_api):
        """Handle not found error."""
        mock_api.get("/api/decisions/nonexistent").mock(
            return_value=Response(404, json={"error": "Decision not found"})
        )

        with pytest.raises(NotFoundError, match="Decision not found"):
            client.decisions.get("nonexistent")


class TestDecisionsAddContext:
    """Tests for adding context to a decision."""

    def test_add_context(self, client, mock_api, mock_context):
        """Add context to a decision."""
        mock_api.post("/api/decisions/123/context").mock(
            return_value=Response(201, json=mock_context)
        )

        context = client.decisions.add_context(
            decision_id="123",
            source="SLACK",
            content="Customer mentioned competitor pricing",
        )

        assert context.source.value == "SLACK"
        assert "competitor" in context.content


class TestAsyncDecisions:
    """Tests for async decisions operations."""

    @pytest.mark.asyncio
    async def test_async_create_decision(self, async_client, mock_api, mock_decision):
        """Create a decision asynchronously."""
        mock_api.post("/api/decisions").mock(
            return_value=Response(201, json=mock_decision)
        )

        decision = await async_client.decisions.create(
            agent_id="test-agent",
            action_taken="Approved discount",
            confidence=0.85,
        )

        assert isinstance(decision, Decision)
        assert decision.id == mock_decision["id"]
