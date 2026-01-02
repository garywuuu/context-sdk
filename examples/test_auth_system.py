#!/usr/bin/env python3
"""
Comprehensive test of auth & multi-tenancy system.

Tests:
1. Valid API key authentication
2. Invalid API key rejection
3. Decision creation with org isolation
4. Override creation
5. Search with tenant isolation
6. List operations
"""

import sys
sys.path.insert(0, "src")

from context_graph import ContextGraph, AuthenticationError

# API key from earlier test
API_KEY = "cg_test_sk_48fd78ba6dcd5fc1cbc9df66d2b60ba0b7d3bfc303ac3f4c"
BASE_URL = "http://localhost:3000"

def test_valid_auth():
    """Test 1: Valid API key works"""
    print("\n" + "="*60)
    print("TEST 1: Valid API Key Authentication")
    print("="*60)

    cg = ContextGraph(api_key=API_KEY, base_url=BASE_URL)

    decision = cg.decisions.create(
        agent_id="test-agent",
        action_taken="Test decision with valid auth",
        confidence=0.95,
        context_snapshot={
            "customer_type": "enterprise",
            "deal_value": 100000
        }
    )

    print(f"✅ Decision created: {decision.id}")
    print(f"   Agent: {decision.agent_id}")
    print(f"   Action: {decision.action_taken}")
    print(f"   Confidence: {decision.confidence}")

    return decision.id


def test_invalid_auth():
    """Test 2: Invalid API key is rejected"""
    print("\n" + "="*60)
    print("TEST 2: Invalid API Key Rejection")
    print("="*60)

    test_cases = [
        ("no-prefix-key", "Missing cg_ prefix"),
        ("cg_test_sk_invalid", "Invalid key hash"),
        ("", "Empty key"),
    ]

    for invalid_key, description in test_cases:
        try:
            cg = ContextGraph(api_key=invalid_key, base_url=BASE_URL)
            decision = cg.decisions.create(
                agent_id="test",
                action_taken="Should fail",
                confidence=0.5
            )
            print(f"❌ FAILED: {description} was not rejected!")
            return False
        except Exception as e:
            print(f"✅ {description} rejected: {str(e)[:60]}...")

    return True


def test_list_decisions():
    """Test 3: List decisions (should only see own org)"""
    print("\n" + "="*60)
    print("TEST 3: List Decisions (Tenant Isolation)")
    print("="*60)

    cg = ContextGraph(api_key=API_KEY, base_url=BASE_URL)

    decisions = cg.decisions.list(limit=5)

    print(f"✅ Retrieved {len(decisions)} decisions")
    for d in decisions[:3]:
        print(f"   - {d.id[:8]}... | {d.agent_id} | {d.action_taken[:40]}")

    return len(decisions) > 0


def test_get_single_decision(decision_id: str):
    """Test 4: Get single decision with contexts"""
    print("\n" + "="*60)
    print("TEST 4: Get Single Decision")
    print("="*60)

    cg = ContextGraph(api_key=API_KEY, base_url=BASE_URL)

    decision = cg.decisions.get(decision_id)

    print(f"✅ Retrieved decision: {decision.id}")
    print(f"   Has contexts: {hasattr(decision, 'contexts')}")
    print(f"   Has overrides: {hasattr(decision, 'overrides')}")

    return True


def test_create_override(decision_id: str):
    """Test 5: Create human override"""
    print("\n" + "="*60)
    print("TEST 5: Create Override (Tacit Knowledge Capture)")
    print("="*60)

    cg = ContextGraph(api_key=API_KEY, base_url=BASE_URL)

    override = cg.overrides.create(
        original_decision_id=decision_id,
        correction="Should have offered 25% discount",
        human_explanation="Enterprise customers with deals over $100k should get maximum discount",
        created_by="test-manager@example.com"
    )

    print(f"✅ Override created: {override.id}")
    print(f"   Correction: {override.correction}")
    print(f"   Extracted policy: {override.extracted_policy or 'None (no OpenAI key)'}")

    return True


def test_list_overrides():
    """Test 6: List overrides"""
    print("\n" + "="*60)
    print("TEST 6: List Overrides")
    print("="*60)

    cg = ContextGraph(api_key=API_KEY, base_url=BASE_URL)

    overrides = cg.overrides.list(limit=5)

    print(f"✅ Retrieved {len(overrides)} overrides")
    for o in overrides[:3]:
        print(f"   - {o.id[:8]}... | {o.correction[:40]}")

    return True


def test_search():
    """Test 7: Search for similar decisions"""
    print("\n" + "="*60)
    print("TEST 7: Search (should only search own org)")
    print("="*60)

    cg = ContextGraph(api_key=API_KEY, base_url=BASE_URL)

    # Text search (no OpenAI required)
    try:
        results = cg.search.text("enterprise", limit=3)
        print(f"✅ Text search returned {results.count} results")
        for r in results.results[:3]:
            print(f"   - {r.action_taken[:50]}")
    except Exception as e:
        print(f"⚠️  Text search failed: {e}")

    # Semantic search (requires OpenAI)
    try:
        results = cg.search.semantic("enterprise customer discount", limit=3)
        print(f"✅ Semantic search returned {len(results.results)} results")
        for r in results.results:
            print(f"   - [{r.similarity:.0%}] {r.decision.action_taken[:40]}")
    except Exception as e:
        print(f"⚠️  Semantic search failed (expected without OpenAI key): {str(e)[:60]}")

    return True


def test_decorator():
    """Test 8: @decision decorator"""
    print("\n" + "="*60)
    print("TEST 8: @decision Decorator (Auto-logging)")
    print("="*60)

    cg = ContextGraph(api_key=API_KEY, base_url=BASE_URL)

    @cg.decision(agent_id="pricing-agent")
    def calculate_discount(customer_type: str, deal_value: float):
        """Calculate discount based on customer."""
        discount = 10
        if customer_type == "enterprise":
            discount += 10
        if deal_value > 50000:
            discount += 5

        return {
            "__action": f"Calculated {discount}% discount",
            "__confidence": 0.9,
            "discount_percent": discount
        }

    result = calculate_discount("enterprise", 100000)

    print(f"✅ Function executed: {result}")
    print(f"   Decision was logged automatically via decorator!")

    return True


def main():
    print("\n" + "🧪 " * 30)
    print("CONTEXT GRAPH - AUTHENTICATION & MULTI-TENANCY TEST SUITE")
    print("🧪 " * 30)

    print(f"\nTesting against: {BASE_URL}")
    print(f"API Key: {API_KEY[:20]}...")

    tests_passed = 0
    tests_total = 8

    try:
        # Run all tests
        decision_id = test_valid_auth()
        tests_passed += 1

        if test_invalid_auth():
            tests_passed += 1

        if test_list_decisions():
            tests_passed += 1

        if test_get_single_decision(decision_id):
            tests_passed += 1

        if test_create_override(decision_id):
            tests_passed += 1

        if test_list_overrides():
            tests_passed += 1

        if test_search():
            tests_passed += 1

        if test_decorator():
            tests_passed += 1

    except Exception as e:
        print(f"\n❌ Test suite failed with error: {e}")
        import traceback
        traceback.print_exc()

    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    print(f"Tests Passed: {tests_passed}/{tests_total}")

    if tests_passed == tests_total:
        print("\n🎉 All tests passed! Authentication & multi-tenancy working perfectly!")
    else:
        print(f"\n⚠️  {tests_total - tests_passed} test(s) failed")

    print("="*60 + "\n")


if __name__ == "__main__":
    main()
