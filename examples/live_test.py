#!/usr/bin/env python3
"""
Live integration test against the Context Graph API.

Prerequisites:
1. Start the Next.js API: cd ~/Desktop/context && npm run dev
2. Run this script: python examples/live_test.py
"""

import sys
sys.path.insert(0, "src")

from context_graph import ContextGraph, ContextGraphError

# Initialize client (no API key needed for localhost)
cg = ContextGraph(
    api_key="test-key",  # Your API doesn't require auth yet
    base_url="http://localhost:3000",
)

def test_create_decision():
    """Test creating a decision."""
    print("\n1. Creating a decision...")

    decision = cg.decisions.create(
        agent_id="sales-agent",
        action_taken="Approved 20% discount for enterprise customer",
        confidence=0.85,
        context_snapshot={
            "customer_type": "enterprise",
            "deal_value": 500000,
            "churn_risk": "high",
        },
        policies_evaluated=[
            {
                "policy_id": "max-discount",
                "policy_name": "Maximum Discount Policy",
                "passed": True,
                "details": "20% is within 25% limit",
            }
        ],
    )

    print(f"   Created decision: {decision.id}")
    print(f"   Agent: {decision.agent_id}")
    print(f"   Action: {decision.action_taken}")
    print(f"   Confidence: {decision.confidence}")

    return decision


def test_list_decisions():
    """Test listing decisions."""
    print("\n2. Listing decisions...")

    decisions = cg.decisions.list(limit=5)

    print(f"   Found {len(decisions)} decisions")
    for d in decisions[:3]:
        print(f"   - {d.agent_id}: {d.action_taken[:50]}...")

    return decisions


def test_semantic_search(query: str = "enterprise customer wants a discount"):
    """Test semantic search."""
    print(f"\n3. Semantic search: '{query}'...")

    results = cg.search.semantic(query, limit=3)

    print(f"   Query: {results.query}")
    print(f"   Found {len(results.results)} similar decisions")

    for r in results.results:
        print(f"   - [{r.similarity:.0%}] {r.decision.action_taken[:50]}...")

    return results


def test_create_override(decision_id: str):
    """Test creating an override."""
    print(f"\n4. Creating override for decision {decision_id[:8]}...")

    override = cg.overrides.create(
        original_decision_id=decision_id,
        correction="Should have offered 25% discount, not 20%",
        human_explanation="Enterprise customers at $500k+ with high churn risk warrant maximum discount",
        created_by="sales-manager@company.com",
    )

    print(f"   Override ID: {override.id}")
    print(f"   Correction: {override.correction}")
    print(f"   Extracted Policy: {override.extracted_policy}")

    return override


def test_decorator():
    """Test the @decision decorator."""
    print("\n5. Testing @decision decorator...")

    @cg.decision(agent_id="pricing-agent")
    def calculate_discount(customer_type: str, deal_value: float, churn_risk: str):
        """Calculate discount for customer."""
        base_discount = 0.10

        if customer_type == "enterprise":
            base_discount += 0.10

        if churn_risk == "high":
            base_discount += 0.05

        return {
            "__action": f"Calculated {base_discount*100:.0f}% discount",
            "__confidence": 0.95,
            "discount_percent": base_discount * 100,
        }

    result = calculate_discount("enterprise", 500000, "high")

    print(f"   Function returned: {result}")
    print("   Decision was logged automatically!")

    return result


def main():
    print("=" * 60)
    print("Context Graph SDK - Live Integration Test")
    print("=" * 60)
    print(f"API: {cg._http.base_url}")

    try:
        # Test 1: Create a decision
        decision = test_create_decision()

        # Test 2: List decisions
        test_list_decisions()

        # Test 3: Semantic search
        test_semantic_search()

        # Test 4: Create an override
        test_create_override(decision.id)

        # Test 5: Decorator
        test_decorator()

        print("\n" + "=" * 60)
        print("All tests passed!")
        print("=" * 60)

    except ContextGraphError as e:
        print(f"\nAPI Error: {e}")
        print("\nMake sure the Next.js API is running:")
        print("  cd ~/Desktop/context && npm run dev")
        sys.exit(1)


if __name__ == "__main__":
    main()
