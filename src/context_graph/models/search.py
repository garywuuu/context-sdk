"""Search-related models."""

from typing import List

from pydantic import BaseModel, Field

from .contexts import Context
from .decisions import Decision


class SearchResult(BaseModel):
    """A single search result with similarity score."""

    decision: Decision
    similarity: float = Field(ge=0.0, le=1.0)
    contexts: List[Context] = Field(default_factory=list)


class SearchResponse(BaseModel):
    """Response from semantic search."""

    query: str
    results: List[SearchResult]
    count: int


class TextSearchResponse(BaseModel):
    """Response from text search fallback."""

    query: str
    results: List[Decision]
    count: int
