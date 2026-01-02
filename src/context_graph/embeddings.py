"""Optional OpenAI embeddings client for client-side embedding generation."""

import os
from typing import List, Optional

from .exceptions import EmbeddingError

try:
    from openai import AsyncOpenAI, OpenAI

    HAS_OPENAI = True
except ImportError:
    HAS_OPENAI = False


class EmbeddingClient:
    """Client for generating embeddings using OpenAI.

    This is optional - if not configured, the server will generate embeddings.
    Client-side embedding generation can be useful for:
    - Reducing server load
    - Using a different embedding model
    - Pre-computing embeddings before API calls
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "text-embedding-3-small",
    ):
        if not HAS_OPENAI:
            raise ImportError(
                "OpenAI package required for client-side embeddings. "
                "Install with: pip install context-graph[embeddings]"
            )

        self.api_key = api_key or os.environ.get("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError(
                "OpenAI API key required. Pass api_key or set OPENAI_API_KEY."
            )

        self.model = model
        self._client = OpenAI(api_key=self.api_key)
        self._async_client: Optional[AsyncOpenAI] = None

    def generate(self, text: str) -> List[float]:
        """Generate embedding for text synchronously."""
        try:
            response = self._client.embeddings.create(
                model=self.model,
                input=text,
            )
            return response.data[0].embedding
        except Exception as e:
            raise EmbeddingError(f"Failed to generate embedding: {e}") from e

    async def agenerate(self, text: str) -> List[float]:
        """Generate embedding for text asynchronously."""
        if self._async_client is None:
            self._async_client = AsyncOpenAI(api_key=self.api_key)

        try:
            response = await self._async_client.embeddings.create(
                model=self.model,
                input=text,
            )
            return response.data[0].embedding
        except Exception as e:
            raise EmbeddingError(f"Failed to generate embedding: {e}") from e
