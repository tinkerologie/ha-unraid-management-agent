"""Exceptions for the Uma API client."""

from __future__ import annotations

import re
from typing import Final

UMA_TOKEN_PATTERN: Final = re.compile(r"\buma_[A-Za-z0-9_-]+")


def redact_uma_tokens(text: str, replacement: str = "[REDACTED]") -> str:
    """Replace embedded uma_* bearer token secrets in text."""
    return UMA_TOKEN_PATTERN.sub(replacement, text)


class UnraidAPIError(Exception):
    """Base exception for all Unraid API errors."""

    def __init__(
        self,
        message: str,
        error_code: str | None = None,
        status_code: int | None = None,
    ):
        super().__init__(message)
        self.message = message
        self.error_code = error_code
        self.status_code = status_code


class UnraidConnectionError(UnraidAPIError):
    """Exception raised when unable to connect to the Unraid API."""


class UnraidAuthenticationError(UnraidAPIError):
    """Exception raised when the agent rejects the API token (HTTP 401)."""


class UnraidForbiddenError(UnraidAPIError):
    """Exception raised when the token lacks permission for an action (HTTP 403)."""


class UnraidInsufficientStorageError(UnraidAPIError):
    """Exception raised when the server lacks free storage space (HTTP 507)."""


class UnraidTimeoutError(UnraidConnectionError):
    """
    Exception raised when a request to the Unraid API times out.

    Distinct from other connection errors so callers can flag a stalled
    (running but unresponsive) Unraid Management Agent plugin.
    """


class UnraidNotFoundError(UnraidAPIError):
    """Exception raised when a resource is not found (404)."""


class UnraidConflictError(UnraidAPIError):
    """Exception raised when there's a resource conflict (409)."""


class UnraidDynamicCollectionModeError(UnraidConflictError):
    """Exception raised when the agent manages collector intervals (409, Dynamic mode)."""


class UnraidRateLimitError(UnraidAPIError):
    """Exception raised when rate limited by the API (429)."""

    def __init__(
        self,
        message: str = "Too Many Requests",
        retry_after: float | None = None,
        **kwargs: object,
    ):
        super().__init__(message, error_code="RATE_LIMITED", status_code=429)
        self.retry_after = retry_after


class UnraidValidationError(UnraidAPIError):
    """Exception raised when request validation fails (400)."""
