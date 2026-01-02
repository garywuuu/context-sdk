"""Capability-related models."""

from datetime import datetime
from typing import Any, Dict, Literal, Optional

from pydantic import BaseModel, Field


class Capability(BaseModel):
    """An organizational capability (what the org can do)."""

    id: str
    organization_id: str
    name: str
    description: Optional[str] = None
    category: Optional[str] = None  # 'product', 'service', 'technical'
    strength: Literal["strong", "moderate", "weak", "none"]
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime
    updated_at: datetime

    model_config = {"extra": "ignore"}


class CapabilityCreate(BaseModel):
    """Request model for creating a capability."""

    name: str
    description: Optional[str] = None
    category: Optional[str] = None
    strength: Literal["strong", "moderate", "weak", "none"]
    metadata: Dict[str, Any] = Field(default_factory=dict)
