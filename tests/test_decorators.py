"""Tests for the @decision decorator."""

import pytest
from httpx import Response

from context_graph import ContextGraph


class TestDecisionDecorator:
    """Tests for the @cg.decision() decorator."""

    def test_decorator_logs_decision(self, client, mock_api, mock_decision):
        """Decorator logs a decision after function execution."""
        mock_api.post("/api/decisions").mock(
            return_value=Response(201, json=mock_decision)
        )

        @client.decision(agent_id="test-agent")
        def approve_discount(amount: int):
            return {"approved": True, "amount": amount}

        result = approve_discount(100)

        assert result == {"approved": True, "amount": 100}
        assert mock_api.calls.call_count == 1

    def test_decorator_captures_args(self, client, mock_api, mock_decision):
        """Decorator captures function arguments in context_snapshot."""
        mock_api.post("/api/decisions").mock(
            return_value=Response(201, json=mock_decision)
        )

        @client.decision(agent_id="test-agent")
        def process_order(customer_id: str, amount: float):
            return {"processed": True}

        process_order("cust-123", 500.0)

        # Verify the request was made with args in context
        request = mock_api.calls.last.request
        body_bytes = request.content
        import json

        body = json.loads(body_bytes)
        assert body["context_snapshot"]["customer_id"] == "cust-123"
        assert body["context_snapshot"]["amount"] == 500.0

    def test_decorator_custom_action(self, client, mock_api, mock_decision):
        """Decorator uses __action from return value."""
        mock_api.post("/api/decisions").mock(
            return_value=Response(201, json=mock_decision)
        )

        @client.decision(agent_id="test-agent")
        def approve_discount(amount: int):
            return {
                "__action": "Approved 20% enterprise discount",
                "__confidence": 0.95,
                "amount": amount,
            }

        result = approve_discount(100)

        # Special keys should be extracted, not in result
        assert result == {
            "__action": "Approved 20% enterprise discount",
            "__confidence": 0.95,
            "amount": 100,
        }

        # Verify action was sent correctly
        request = mock_api.calls.last.request
        import json

        body = json.loads(request.content)
        assert body["action_taken"] == "Approved 20% enterprise discount"
        assert body["confidence"] == 0.95

    def test_decorator_no_capture_args(self, client, mock_api, mock_decision):
        """Decorator can skip capturing args."""
        mock_api.post("/api/decisions").mock(
            return_value=Response(201, json=mock_decision)
        )

        @client.decision(agent_id="test-agent", capture_args=False)
        def process_secret(password: str):
            return "done"

        process_secret("super-secret")

        request = mock_api.calls.last.request
        import json

        body = json.loads(request.content)
        assert body["context_snapshot"] == {}

    def test_decorator_handles_logging_failure(self, client, mock_api):
        """Decorator doesn't fail the function if logging fails."""
        mock_api.post("/api/decisions").mock(
            return_value=Response(500, json={"error": "Server error"})
        )

        @client.decision(agent_id="test-agent")
        def important_function():
            return "result"

        # Should not raise, just warn
        with pytest.warns(UserWarning, match="Failed to log decision"):
            result = important_function()

        assert result == "result"
