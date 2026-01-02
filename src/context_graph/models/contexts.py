"""Context-related models."""

from datetime import datetime
from enum import Enum
from typing import Any, Dict, Optional

from pydantic import BaseModel, Field


class ContextSource(str, Enum):
    """Source types for context data."""

    CRM = "CRM"
    EMAIL = "EMAIL"
    SLACK = "SLACK"
    DOCUMENT = "DOCUMENT"
    AGENT_REASONING = "AGENT_REASONING"
    HUMAN_INPUT = "HUMAN_INPUT"
    API = "API"
    OTHER = "OTHER"


class Context(BaseModel):
    """Additional context attached to a decision."""

    id: str
    decision_id: str
    source: ContextSource
    content: str
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime

    model_config = {"extra": "ignore"}
