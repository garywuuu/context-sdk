"""Tests for overrides resource."""

import pytest
from httpx import Response

from context_graph import Override, OverrideWithDecision


class TestOverridesCreate:
    """Tests for creating overrides."""

    def test_create_override(self, client, mock_api, mock_override):
        """Create an override successfully."""
        mock_api.post("/api/overrides").mock(
            return_value=Response(201, json=mock_override)
        )

        override = client.overrides.create(
            original_decision_id="123e4567-e89b-12d3-a456-426614174000",
            correction="Should have given 15% discount",
            human_explanation="First-time customers get lower discounts",
            created_by="manager@company.com",
        )

        assert isinstance(override, Override)
        assert override.correction == "Should have given 15% discount"
        assert override.extracted_policy is not None

    def test_create_override_extracts_policy(self, client, mock_api, mock_override):
        """Verify policy extraction is included."""
        mock_api.post("/api/overrides").mock(
            return_value=Response(201, json=mock_override)
        )

        override = client.overrides.create(
            original_decision_id="123e4567-e89b-12d3-a456-426614174000",
            correction="Should have given 15% discount",
            human_explanation="First-time customers get lower discounts",
        )

        assert "15%" in override.extracted_policy


class TestOverridesList:
    """Tests for listing overrides."""

    def test_list_overrides(self, client, mock_api, mock_override):
        """List overrides successfully."""
        override_with_decision = {
            **mock_override,
            "decisions": {"agent_id": "test-agent", "action_taken": "Approved discount"},
        }
        mock_api.get("/api/overrides").mock(
            return_value=Response(200, json=[override_with_decision])
        )

        overrides = client.overrides.list()

        assert len(overrides) == 1
        assert isinstance(overrides[0], OverrideWithDecision)

    def test_list_policies_only(self, client, mock_api, mock_override):
        """List only overrides with extracted policies."""
        override_with_decision = {
            **mock_override,
            "decisions": None,
        }
        mock_api.get("/api/overrides").mock(
            return_value=Response(200, json=[override_with_decision])
        )

        overrides = client.overrides.list(policies_only=True)

        assert len(overrides) == 1


class TestAsyncOverrides:
    """Tests for async overrides operations."""

    @pytest.mark.asyncio
    async def test_async_create_override(self, async_client, mock_api, mock_override):
        """Create an override asynchronously."""
        mock_api.post("/api/overrides").mock(
            return_value=Response(201, json=mock_override)
        )

        override = await async_client.overrides.create(
            original_decision_id="123e4567-e89b-12d3-a456-426614174000",
            correction="Should have given 15% discount",
            human_explanation="First-time customers get lower discounts",
        )

        assert isinstance(override, Override)
