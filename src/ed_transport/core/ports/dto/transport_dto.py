"""Boundary Data Transfer Objects (DTOs) for driving and driven ports."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from ...domain.exceptions import (
    DomainValidationError,
    TransportError,
)
from ..base import DataTransferObject


@dataclass(frozen=True)
class HttpRequestDTO(DataTransferObject):
    """Immutable data transfer object representing an outbound HTTP request."""

    url: str
    method: str = "GET"
    headers: Mapping[str, str] = frozenset()  # type: ignore[assignment]
    body: bytes = b""
    timeout: float = 30.0

    def __post_init__(self) -> None:
        """Validates request invariants."""
        if not self.url or not (self.url.startswith("http://") or self.url.startswith("https://")):
            raise DomainValidationError(f"Invalid request URL scheme: '{self.url}'")
        if self.method not in {"GET", "POST", "PUT", "DELETE", "HEAD", "OPTIONS", "PATCH"}:
            raise DomainValidationError(f"Invalid or unsupported HTTP method: '{self.method}'")
        if self.timeout <= 0.0:
            raise DomainValidationError(f"Request timeout must be positive, got {self.timeout}")


@dataclass(frozen=True)
class HttpResponseDTO(DataTransferObject):
    """Immutable data transfer object representing a received HTTP response."""

    status_code: int
    headers: Mapping[str, str]
    body: bytes

    def __post_init__(self) -> None:
        """Validates response invariants."""
        if not (100 <= self.status_code <= 599):
            raise DomainValidationError(f"Invalid HTTP status code: {self.status_code}")

    @property
    def is_success(self) -> bool:
        """Returns True if status code is in 2xx range."""
        return 200 <= self.status_code < 300

    @property
    def text(self) -> str:
        """Decodes body bytes as UTF-8 string."""
        return self.body.decode("utf-8", errors="replace")

    def json(self) -> Any:
        """Parses response body bytes as a JSON object."""
        if not self.body or not self.body.strip():
            raise DomainValidationError("Cannot parse JSON from empty response body")
        try:
            return __import__("json").loads(self.body.decode("utf-8"))
        except (UnicodeDecodeError, ValueError) as exc:
            raise DomainValidationError(f"Invalid JSON response body: {exc}") from exc

    def raise_for_status(self) -> None:
        """Raises TransportError if response represents an HTTP 4xx or 5xx error."""
        if 400 <= self.status_code < 600:
            raise TransportError(f"HTTP {self.status_code} Error: {self.text[:200]}")


@dataclass(frozen=True)
class RawStreamEventDTO(DataTransferObject):
    """Immutable representation of an unparsed Server-Sent Event frame."""

    event_type: str
    data: str
    id: str | None = None
    retry: int | None = None


@dataclass(frozen=True)
class SpoolRecordDTO(DataTransferObject):
    """Immutable representation of an enqueued offline request record."""

    sequence_id: int
    request: HttpRequestDTO
    created_at: float
    retry_count: int = 0


@dataclass(frozen=True)
class ProblemDetailsDTO(DataTransferObject):
    """Immutable RFC 7807 Problem Details representation parsed from HTTP error responses."""

    status: int
    title: str
    detail: str = ""
    type: str = "about:blank"
    instance: str = ""

    def __post_init__(self) -> None:
        """Validates RFC 7807 HTTP status invariants."""
        if not (100 <= self.status <= 599):
            raise DomainValidationError(f"Invalid RFC 7807 status code: {self.status}")
        if not self.title or not self.title.strip():
            raise DomainValidationError("RFC 7807 title cannot be empty")
