"""Context Graph Python SDK - Decision tracking for AI agents."""

from ._version import __version__

# Main clients
from .client import AsyncContextGraph, ContextGraph

# Models
from .models.contexts import Context, ContextSource
from .models.decisions import Decision, DecisionSource, DecisionWithRelations, PolicyEvaluation
from .models.overrides import Override, OverrideWithDecision
from .models.capabilities import Capability, CapabilityCreate
from .models.goals import Goal, GoalCreate, SuccessMetric
from .models.patterns import (
    Pattern,
    PatternCondition,
    PatternOutcome,
    PatternDiscoveryRequest,
    PatternDiscoveryResult,
)
from .models.requests import (
    AddContextRequest,
    CreateDecisionRequest,
    CreateOverrideRequest,
    SemanticSearchRequest,
)
from .models.search import SearchResponse, SearchResult, TextSearchResponse

# Exceptions
from .exceptions import (
    APIError,
    AuthenticationError,
    AuthorizationError,
    ConnectionError,
    ContextGraphError,
    EmbeddingError,
    NotFoundError,
    RateLimitError,
    ServerError,
    TimeoutError,
    ValidationError,
)

__all__ = [
    # Version
    "__version__",
    # Clients
    "ContextGraph",
    "AsyncContextGraph",
    # Decision models
    "Decision",
    "DecisionSource",
    "DecisionWithRelations",
    "PolicyEvaluation",
    # Context models
    "Context",
    "ContextSource",
    # Override models
    "Override",
    "OverrideWithDecision",
    # Capability models
    "Capability",
    "CapabilityCreate",
    # Goal models
    "Goal",
    "GoalCreate",
    "SuccessMetric",
    # Pattern models
    "Pattern",
    "PatternCondition",
    "PatternOutcome",
    "PatternDiscoveryRequest",
    "PatternDiscoveryResult",
    # Search models
    "SearchResult",
    "SearchResponse",
    "TextSearchResponse",
    # Request models
    "CreateDecisionRequest",
    "AddContextRequest",
    "CreateOverrideRequest",
    "SemanticSearchRequest",
    # Exceptions
    "ContextGraphError",
    "APIError",
    "AuthenticationError",
    "AuthorizationError",
    "NotFoundError",
    "ValidationError",
    "RateLimitError",
    "ServerError",
    "ConnectionError",
    "TimeoutError",
    "EmbeddingError",
]
