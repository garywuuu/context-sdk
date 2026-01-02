"""Override-related models."""

from datetime import datetime
from typing import Any, Dict, Optional

from pydantic import BaseModel


class Override(BaseModel):
    """A human correction to an agent decision."""

    id: str
    original_decision_id: str
    correction: str
    human_explanation: str
    extracted_policy: Optional[str] = None
    created_by: Optional[str] = None
    created_at: datetime

    model_config = {"extra": "ignore"}


class OverrideWithDecision(Override):
    """Override with the original decision details."""

    decisions: Optional[Dict[str, Any]] = None
