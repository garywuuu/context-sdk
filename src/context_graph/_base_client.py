"""Base HTTP client logic shared between sync and async clients."""

import os
from typing import Any, Optional

from ._version import __version__
from .exceptions import (
    APIError,
    AuthenticationError,
    AuthorizationError,
    ContextGraphError,
    NotFoundError,
    RateLimitError,
    ServerError,
    ValidationError,
)

DEFAULT_BASE_URL = "http://localhost:3000"
DEFAULT_TIMEOUT = 30.0
DEFAULT_MAX_RETRIES = 3


class BaseClient:
    """Abstract base class for Context Graph HTTP clients."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        timeout: float = DEFAULT_TIMEOUT,
        max_retries: int = DEFAULT_MAX_RETRIES,
    ):
        self.api_key = api_key or os.environ.get("CONTEXT_GRAPH_API_KEY")
        if not self.api_key:
            raise ValueError(
                "API key required. Pass api_key or set CONTEXT_GRAPH_API_KEY environment variable."
            )

        self.base_url = (
            base_url or os.environ.get("CONTEXT_GRAPH_BASE_URL") or DEFAULT_BASE_URL
        ).rstrip("/")

        self.timeout = timeout
        self.max_retries = max_retries

    def _build_headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "User-Agent": f"context-graph-python/{__version__}",
        }

    def _parse_error_response(
        self,
        status_code: int,
        response_body: Any,
    ) -> ContextGraphError:
        """Map HTTP status codes to appropriate exceptions."""
        message = "Unknown error"

        if isinstance(response_body, dict):
            message = response_body.get("error", str(response_body))
        elif isinstance(response_body, str):
            message = response_body

        kwargs = {"status_code": status_code, "response_body": response_body}

        if status_code == 400 or status_code == 422:
            return ValidationError(message, **kwargs)
        elif status_code == 401:
            return AuthenticationError(message, **kwargs)
        elif status_code == 403:
            return AuthorizationError(message, **kwargs)
        elif status_code == 404:
            return NotFoundError(message, **kwargs)
        elif status_code == 429:
            return RateLimitError(message, **kwargs)
        elif status_code >= 500:
            return ServerError(message, **kwargs)
        else:
            return APIError(message, **kwargs)

    def _should_retry(self, status_code: int, attempt: int) -> bool:
        """Determine if request should be retried."""
        if attempt >= self.max_retries:
            return False
        # Retry on 429 (rate limit) and 5xx (server errors)
        return status_code == 429 or status_code >= 500

    def _get_retry_delay(
        self, attempt: int, retry_after: Optional[int] = None
    ) -> float:
        """Calculate exponential backoff delay."""
        if retry_after:
            return float(retry_after)
        # Exponential backoff: 1s, 2s, 4s, 8s... capped at 30s
        return min(2**attempt, 30)
