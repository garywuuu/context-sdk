#!/usr/bin/env python3
"""
Demo: Sales Agent with Context Graph Integration

This shows the full value prop:
1. Agent logs every decision automatically via decorator
2. Agent queries precedent before making decisions
3. Humans can override and the system learns

Run: python examples/sales_agent_demo.py
"""

import sys
sys.path.insert(0, "src")

from context_graph import ContextGraph

cg = ContextGraph(api_key="demo", base_url="http://localhost:3000")


# =============================================================================
# PART 1: Automatic Decision Logging via Decorator
# =============================================================================

@cg.decision(agent_id="sales-agent-v2")
def handle_discount_request(
    customer_name: str,
    customer_type: str,
    deal_value: float,
    years_as_customer: int,
    churn_signals: list[str],
):
    """
    Agent decides on discount based on rules.
    The @cg.decision decorator automatically logs this to Context Graph.
    """
    # Start with base discount
    discount = 10

    # Enterprise customers get more
    if customer_type == "enterprise":
        discount += 5

    # High-value deals get more
    if deal_value > 100_000:
        discount += 5

    # Long-term customers get loyalty bonus
    if years_as_customer >= 3:
        discount += 3

    # Churn risk increases discount
    if "competitor_mention" in churn_signals:
        discount += 5
    if "renewal_hesitation" in churn_signals:
        discount += 3

    # Cap at 25%
    discount = min(discount, 25)

    return {
        "__action": f"Offered {discount}% discount to {customer_name}",
        "__confidence": 0.85 if discount < 20 else 0.70,  # Less confident on big discounts
        "discount_percent": discount,
        "reasoning": f"Base 10% + adjustments for {customer_type}, ${deal_value:,.0f} deal",
    }


# =============================================================================
# PART 2: Query Precedent Before Deciding
# =============================================================================

def handle_discount_with_precedent(customer_name: str, situation: str, **kwargs):
    """
    Enhanced flow: Check precedent BEFORE making a decision.
    This is the key value prop - learning from past decisions.
    """
    print(f"\n🔍 Checking precedent for: '{situation}'")

    # Search for similar past situations
    results = cg.search.semantic(situation, limit=3, threshold=0.6)

    if results.results:
        print(f"   Found {len(results.results)} similar past decisions:")
        for r in results.results:
            was_overridden = "(was corrected)" if hasattr(r.decision, 'overrides') else ""
            print(f"   • [{r.similarity:.0%}] {r.decision.action_taken} {was_overridden}")

        # Use the most similar decision as guidance
        best_match = results.results[0]
        print(f"\n   📊 Suggested approach based on precedent:")
        print(f"      Previous action: {best_match.decision.action_taken}")
        print(f"      Context: {best_match.decision.context_snapshot}")
    else:
        print("   No similar precedent found - using default rules")

    # Make the decision (which gets logged)
    return handle_discount_request(customer_name=customer_name, **kwargs)


# =============================================================================
# PART 3: Human Override Capture
# =============================================================================

def simulate_human_override(decision_id: str):
    """
    When a human corrects the agent, we capture tacit knowledge.
    The API auto-extracts a generalizable policy.
    """
    print("\n👤 Manager Override:")
    print("   'That discount was too low for this situation.'")

    override = cg.overrides.create(
        original_decision_id=decision_id,
        correction="Should have offered 25% discount immediately",
        human_explanation=(
            "When enterprise customers explicitly mention a competitor by name "
            "and have been with us for 3+ years, we should offer maximum discount "
            "without negotiation to show we value the relationship."
        ),
        created_by="sarah.chen@acme.com",
    )

    print(f"\n   ✨ Extracted Policy:")
    print(f"      {override.extracted_policy}")
    print(f"\n   This policy is now searchable for future decisions!")


# =============================================================================
# DEMO FLOW
# =============================================================================

def main():
    print("=" * 70)
    print("Context Graph Demo: Sales Agent with Decision Memory")
    print("=" * 70)

    # Scenario 1: Standard decision (gets logged automatically)
    print("\n" + "=" * 70)
    print("SCENARIO 1: Standard Discount Request")
    print("=" * 70)

    result1 = handle_discount_request(
        customer_name="TechCorp Inc",
        customer_type="enterprise",
        deal_value=75_000,
        years_as_customer=1,
        churn_signals=[],
    )
    print(f"\n✅ Decision: {result1['__action']}")
    print(f"   Confidence: {result1['__confidence']:.0%}")

    # Scenario 2: Check precedent first
    print("\n" + "=" * 70)
    print("SCENARIO 2: High-Stakes Request - Check Precedent First")
    print("=" * 70)

    result2 = handle_discount_with_precedent(
        customer_name="GlobalMega Corp",
        situation="enterprise customer mentioning competitor Salesforce, 3 year relationship, $500k deal at risk",
        customer_type="enterprise",
        deal_value=500_000,
        years_as_customer=4,
        churn_signals=["competitor_mention", "renewal_hesitation"],
    )
    print(f"\n✅ Decision: {result2['__action']}")

    # Scenario 3: Human override (tacit knowledge capture)
    print("\n" + "=" * 70)
    print("SCENARIO 3: Manager Corrects the Decision")
    print("=" * 70)

    # Get the last decision ID
    decisions = cg.decisions.list(agent_id="sales-agent-v2", limit=1)
    if decisions:
        simulate_human_override(decisions[0].id)

    # Scenario 4: Future agent benefits from learned policy
    print("\n" + "=" * 70)
    print("SCENARIO 4: Future Request - Agent Now Has Learned Policy")
    print("=" * 70)

    print("\n🔍 Searching for: 'competitor mention long-term enterprise customer'")
    results = cg.search.semantic(
        "competitor mention long-term enterprise customer discount",
        limit=3,
    )

    if results.results:
        print(f"\n   Agent now finds {len(results.results)} relevant precedents!")
        print("   Including the corrected decision and extracted policy.")
        print("\n   → Future decisions will be more aligned with human judgment.")

    print("\n" + "=" * 70)
    print("Demo Complete!")
    print("=" * 70)
    print("""
Key Takeaways:
1. @cg.decision decorator = zero-effort decision logging
2. cg.search.semantic() = find precedent before deciding
3. cg.overrides.create() = capture tacit knowledge when humans correct
4. Extracted policies = generalizable rules for future agents
    """)


if __name__ == "__main__":
    main()
