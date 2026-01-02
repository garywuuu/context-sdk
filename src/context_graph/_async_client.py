"""Asynchronous HTTP client for Context Graph API."""

import asyncio
from typing import Any, Dict, Optional, Type, TypeVar

import httpx
from pydantic import BaseModel

from ._base_client import BaseClient
from .exceptions import ConnectionError, TimeoutError

T = TypeVar("T", bound=BaseModel)


class AsyncHTTPClient(BaseClient):
    """Asynchronous HTTP client for Context Graph API."""

    def __init__(self, **kwargs: Any):
        super().__init__(**kwargs)
        self._client: Optional[httpx.AsyncClient] = None

    async def _get_client(self) -> httpx.AsyncClient:
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                base_url=self.base_url,
                headers=self._build_headers(),
                timeout=self.timeout,
            )
        return self._client

    async def close(self) -> None:
        """Close the HTTP client."""
        if self._client and not self._client.is_closed:
            await self._client.aclose()
            self._client = None

    async def __aenter__(self) -> "AsyncHTTPClient":
        return self

    async def __aexit__(self, *args: Any) -> None:
        await self.close()

    async def request(
        self,
        method: str,
        path: str,
        *,
        params: Optional[Dict[str, Any]] = None,
        json: Optional[Dict[str, Any]] = None,
        response_model: Optional[Type[T]] = None,
    ) -> Any:
        """Make an async HTTP request with retry logic."""
        client = await self._get_client()
        attempt = 0

        while True:
            try:
                response = await client.request(
                    method,
                    path,
                    params=params,
                    json=json,
                )

                if response.status_code >= 400:
                    try:
                        body = response.json()
                    except Exception:
                        body = response.text

                    if self._should_retry(response.status_code, attempt):
                        retry_after_header = response.headers.get("Retry-After")
                        retry_after = (
                            int(retry_after_header) if retry_after_header else None
                        )
                        delay = self._get_retry_delay(attempt, retry_after)
                        await asyncio.sleep(delay)
                        attempt += 1
                        continue

                    raise self._parse_error_response(response.status_code, body)

                data = response.json()

                if response_model:
                    return response_model.model_validate(data)
                return data

            except httpx.ConnectError as e:
                raise ConnectionError(f"Failed to connect: {e}") from e
            except httpx.TimeoutException as e:
                raise TimeoutError(f"Request timed out: {e}") from e
