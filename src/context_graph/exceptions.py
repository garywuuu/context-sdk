"""Exception hierarchy for Context Graph SDK."""

from typing import Any, Optional


class ContextGraphError(Exception):
    """Base exception for all Context Graph SDK errors."""

    def __init__(
        self,
        message: str,
        *,
        status_code: Optional[int] = None,
        response_body: Optional[Any] = None,
    ):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.response_body = response_body

    def __str__(self) -> str:
        if self.status_code:
            return f"[{self.status_code}] {self.message}"
        return self.message


class APIError(ContextGraphError):
    """Error returned by the Context Graph API."""

    pass


class AuthenticationError(ContextGraphError):
    """Authentication failed (401)."""

    pass


class AuthorizationError(ContextGraphError):
    """Authorization failed (403)."""

    pass


class NotFoundError(ContextGraphError):
    """Resource not found (404)."""

    pass


class ValidationError(ContextGraphError):
    """Request validation failed (400/422)."""

    pass


class RateLimitError(ContextGraphError):
    """Rate limit exceeded (429)."""

    def __init__(
        self,
        message: str,
        *,
        retry_after: Optional[int] = None,
        **kwargs: Any,
    ):
        super().__init__(message, **kwargs)
        self.retry_after = retry_after


class ServerError(ContextGraphError):
    """Server error (5xx)."""

    pass


class ConnectionError(ContextGraphError):
    """Network connection error."""

    pass


class TimeoutError(ContextGraphError):
    """Request timed out."""

    pass


class EmbeddingError(ContextGraphError):
    """Error generating embeddings."""

    pass
