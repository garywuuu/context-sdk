"""Goal-related models."""

from datetime import datetime
from typing import Any, Dict, List, Literal, Optional, Union

from pydantic import BaseModel, Field


class SuccessMetric(BaseModel):
    """A metric for measuring goal success."""

    name: str
    target: Union[str, int, float]
    current: Optional[Union[str, int, float]] = None
    unit: Optional[str] = None


class Goal(BaseModel):
    """An organizational goal (what the org wants to achieve)."""

    id: str
    organization_id: str
    name: str
    description: Optional[str] = None
    priority: Literal["critical", "high", "medium", "low"]
    target_date: Optional[datetime] = None
    status: Literal["active", "achieved", "abandoned"] = "active"
    success_metrics: List[SuccessMetric] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime
    updated_at: datetime

    model_config = {"extra": "ignore"}


class GoalCreate(BaseModel):
    """Request model for creating a goal."""

    name: str
    description: Optional[str] = None
    priority: Literal["critical", "high", "medium", "low"]
    target_date: Optional[datetime] = None
    success_metrics: List[SuccessMetric] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)
