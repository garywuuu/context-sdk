# Context Graph Python SDK

Decision tracking for AI agents. Capture decision traces, search for precedent, and extract tacit knowledge from human overrides.

## Installation

```bash
pip install context-graph
```

For client-side embeddings (optional):

```bash
pip install context-graph[embeddings]
```

## Quick Start

```python
from context_graph import ContextGraph

# Initialize client
cg = ContextGraph(api_key="your-api-key")
# Or set CONTEXT_GRAPH_API_KEY environment variable

# Log a decision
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

print(f"Logged decision: {decision.id}")
```

## Searching for Precedent

Find similar past decisions using semantic search:

```python
# Search for similar decisions
results = cg.search.semantic(
    "enterprise customer threatening to leave, wants discount",
    limit=5,
    threshold=0.7,
)

for result in results.results:
    print(f"Similar: {result.decision.action_taken}")
    print(f"  Similarity: {result.similarity:.0%}")
    print(f"  Context: {result.decision.context_snapshot}")
```

## Recording Human Overrides

Capture tacit knowledge when humans correct agent decisions:

```python
# Record a human override
override = cg.overrides.create(
    original_decision_id=decision.id,
    correction="Should have offered 25% discount, not 20%",
    human_explanation="Enterprise customers at $500k+ with high churn risk warrant maximum discount",
    created_by="sales-manager@company.com",
)

# The API automatically extracts a generalizable policy
print(f"Extracted policy: {override.extracted_policy}")
# → "Enterprise customers with annual value over $500k and high churn risk should receive maximum discount authority"
```

## Decorator for Automatic Logging

Use the `@decision` decorator to automatically log function calls:

```python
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

# This automatically logs the decision with function args as context
result = calculate_discount("enterprise", 500000, "high")
```

## Async Support

Full async support for high-concurrency applications:

```python
import asyncio
from context_graph import AsyncContextGraph

async def main():
    async with AsyncContextGraph(api_key="your-api-key") as cg:
        # Create multiple decisions concurrently
        decisions = await asyncio.gather(
            cg.decisions.create(
                agent_id="agent-1",
                action_taken="Action 1",
                confidence=0.9,
            ),
            cg.decisions.create(
                agent_id="agent-2",
                action_taken="Action 2",
                confidence=0.8,
            ),
        )
        print(f"Created {len(decisions)} decisions")

asyncio.run(main())
```

## API Reference

### Client Initialization

```python
from context_graph import ContextGraph, AsyncContextGraph

# Sync client
cg = ContextGraph(
    api_key="...",                # or CONTEXT_GRAPH_API_KEY env var
    base_url="http://localhost:3000",  # or CONTEXT_GRAPH_BASE_URL env var
    timeout=30.0,                 # Request timeout in seconds
    max_retries=3,                # Retry attempts for failed requests
)

# Async client
async_cg = AsyncContextGraph(...)
```

### Decisions

```python
# Create a decision
decision = cg.decisions.create(
    agent_id="my-agent",
    action_taken="Description of action",
    confidence=0.85,  # 0.0 to 1.0
    context_snapshot={"key": "value"},
    policies_evaluated=[...],
    outcome="Optional outcome",
)

# List decisions
decisions = cg.decisions.list(
    agent_id="my-agent",  # Optional filter
    limit=50,
    offset=0,
)

# Get a single decision with contexts and overrides
decision = cg.decisions.get("decision-id")

# Add context to a decision
context = cg.decisions.add_context(
    decision_id="decision-id",
    source="SLACK",  # CRM, EMAIL, SLACK, DOCUMENT, AGENT_REASONING, HUMAN_INPUT, API, OTHER
    content="Context content",
    metadata={"channel": "#sales"},
)
```

### Overrides

```python
# Create an override (extracts policy automatically)
override = cg.overrides.create(
    original_decision_id="decision-id",
    correction="What should have been done",
    human_explanation="Why the original was wrong",
    created_by="user@example.com",
)

# List overrides
overrides = cg.overrides.list(limit=50)

# List only overrides with extracted policies
policies = cg.overrides.list(policies_only=True)
```

### Search

```python
# Semantic search
response = cg.search.semantic(
    "query text",
    agent_id="my-agent",  # Optional filter
    limit=10,
    threshold=0.7,  # Minimum similarity
)

# Text search fallback
response = cg.search.text("query", limit=10)
```

## Error Handling

```python
from context_graph import (
    ContextGraphError,
    AuthenticationError,
    NotFoundError,
    ValidationError,
    RateLimitError,
    ServerError,
)

try:
    decision = cg.decisions.get("nonexistent-id")
except NotFoundError:
    print("Decision not found")
except AuthenticationError:
    print("Invalid API key")
except RateLimitError as e:
    print(f"Rate limited, retry after {e.retry_after}s")
except ContextGraphError as e:
    print(f"API error: {e.message}")
```

## Development

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Type checking
mypy src/context_graph

# Linting
ruff check src/context_graph
```

## License

MIT
