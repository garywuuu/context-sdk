"""Decision-related models."""

from datetime import datetime
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field


class PolicyEvaluation(BaseModel):
    """Represents a policy check performed during a decision."""

    policy_id: str
    policy_name: str
    passed: bool
    details: Optional[str] = None


class DecisionSource(BaseModel):
    """A weighted context source that informed a decision."""

    type: Literal[
        "CRM", "EMAIL", "SLACK", "MEETING", "DOCUMENT",
        "AGENT_REASONING", "HUMAN_INPUT", "API", "EXTERNAL_DATA", "OTHER"
    ]
    content: str
    weight: float = Field(ge=0.0, le=1.0, description="0-1, higher = more influential")
    participant: Optional[str] = None  # Who provided this
    role: Optional[str] = None  # 'decision_maker' | 'influencer' | 'end_user' | 'technical'
    timestamp: Optional[datetime] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class Decision(BaseModel):
    """An agent decision recorded in the Context Graph."""

    id: str
    agent_id: str
    timestamp: datetime
    action_taken: str
    confidence: float = Field(ge=0.0, le=1.0)
    context_snapshot: Dict[str, Any] = Field(default_factory=dict)
    policies_evaluated: List[PolicyEvaluation] = Field(default_factory=list)
    outcome: Optional[str] = None
    embedding: Optional[List[float]] = None
    # New fields for Context Graph
    reasoning: Optional[str] = None  # WHY the decision was made
    sources: List[DecisionSource] = Field(default_factory=list)  # Weighted sources
    linked_capabilities: List[str] = Field(default_factory=list)  # UUIDs
    linked_goals: List[str] = Field(default_factory=list)  # UUIDs
    created_at: datetime

    model_config = {"extra": "ignore"}


class DecisionWithRelations(Decision):
    """Decision with associated contexts and overrides."""

    contexts: List["Context"] = Field(default_factory=list)
    overrides: List["Override"] = Field(default_factory=list)


# Forward references resolved at module level
from .contexts import Context
from .overrides import Override

DecisionWithRelations.model_rebuild()
