"""Request models for API calls."""

from typing import Any, Dict, List, Optional, Union

from pydantic import BaseModel, Field

from .contexts import ContextSource
from .decisions import DecisionSource, PolicyEvaluation


class CreateDecisionRequest(BaseModel):
    """Request to create a new decision."""

    agent_id: str
    action_taken: str
    confidence: float = Field(ge=0.0, le=1.0)
    context_snapshot: Dict[str, Any] = Field(default_factory=dict)
    policies_evaluated: List[PolicyEvaluation] = Field(default_factory=list)
    outcome: Optional[str] = None
    # New Context Graph fields
    reasoning: Optional[str] = None  # WHY the decision was made
    sources: List[DecisionSource] = Field(default_factory=list)  # Weighted sources


class AddContextRequest(BaseModel):
    """Request to add context to a decision."""

    source: Union[ContextSource, str]
    content: str
    metadata: Dict[str, Any] = Field(default_factory=dict)


class CreateOverrideRequest(BaseModel):
    """Request to record a human override."""

    original_decision_id: str
    correction: str
    human_explanation: str
    created_by: Optional[str] = None


class SemanticSearchRequest(BaseModel):
    """Request for semantic search."""

    query: str
    agent_id: Optional[str] = None
    limit: int = Field(default=10, ge=1, le=100)
    threshold: float = Field(default=0.7, ge=0.0, le=1.0)


class ListDecisionsParams(BaseModel):
    """Parameters for listing decisions."""

    agent_id: Optional[str] = None
    limit: int = Field(default=50, ge=1, le=100)
    offset: int = Field(default=0, ge=0)


class ListOverridesParams(BaseModel):
    """Parameters for listing overrides."""

    limit: int = Field(default=50, ge=1, le=100)
    policies_only: bool = False
