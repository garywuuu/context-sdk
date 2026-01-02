"""Pattern-related models."""

from datetime import datetime
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field


class PatternCondition(BaseModel):
    """A condition that defines when a pattern applies."""

    field: str  # e.g., 'agent_id', 'confidence', 'context_snapshot.customer_type'
    operator: Literal["equals", "contains", "greater_than", "less_than", "exists"]
    value: Any


class PatternOutcome(BaseModel):
    """An outcome associated with a pattern."""

    description: str
    probability: float = Field(ge=0.0, le=1.0)
    metric: Optional[str] = None
    value: Optional[Any] = None


class Pattern(BaseModel):
    """A discovered pattern across decisions."""

    id: str
    organization_id: str
    name: str
    description: Optional[str] = None
    pattern_type: Literal["correlation", "sequence", "anomaly", "success_factor"]
    conditions: List[PatternCondition] = Field(default_factory=list)
    outcomes: List[PatternOutcome] = Field(default_factory=list)
    confidence: float = Field(ge=0.0, le=1.0)
    sample_size: int = 0
    decision_ids: List[str] = Field(default_factory=list)
    is_active: bool = True
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime
    updated_at: datetime

    model_config = {"extra": "ignore"}


class PatternDiscoveryRequest(BaseModel):
    """Request model for pattern discovery."""

    min_sample_size: int = Field(default=5, ge=1)
    confidence_threshold: float = Field(default=0.6, ge=0.0, le=1.0)
    pattern_types: Optional[List[Literal["correlation", "sequence", "anomaly", "success_factor"]]] = None


class PatternDiscoveryResult(BaseModel):
    """Result of pattern discovery."""

    patterns: List[Pattern]
    analyzed_decisions: int
    discovery_timestamp: datetime
