"""Offline unit tests for RFC 7807 ProblemDetailsDTO and TransportHttpError (ADR-0008)."""

from __future__ import annotations

import json

import httpx
import pytest

from ed_transport import ProblemDetailsDTO, TransportError, TransportHttpError
from ed_transport.adapters.driven.stream.sse_stream import (
    SseStreamEngineAdapter,
    parse_problem_details,
)
from ed_transport.core.domain.exceptions import DomainValidationError


def test_problem_details_dto_validation() -> None:
    dto = ProblemDetailsDTO(
        status=429,
        title="Too Many Requests",
        detail="Maximum concurrent SSE stream limit reached (50 clients).",
        instance="/api/v1/stream",
    )
    assert dto.status == 429
    assert dto.type == "about:blank"

    with pytest.raises(DomainValidationError):
        ProblemDetailsDTO(status=99, title="Invalid")
    with pytest.raises(DomainValidationError):
        ProblemDetailsDTO(status=500, title="   ")


def test_parse_problem_details_handles_valid_and_malformed_bodies() -> None:
    body = json.dumps(
        {
            "type": "about:blank",
            "title": "Unauthorized",
            "status": 401,
            "detail": "Missing X-API-Key header",
            "instance": "/api/v1/stream",
        }
    ).encode("utf-8")

    parsed = parse_problem_details(401, body)
    assert parsed is not None
    assert parsed.status == 401
    assert parsed.title == "Unauthorized"
    assert parsed.detail == "Missing X-API-Key header"

    assert parse_problem_details(500, b"not json") is None
    assert parse_problem_details(500, b'{"no_title": true}') is None


@pytest.mark.asyncio
async def test_sse_stream_raises_transport_http_error_with_rfc7807_problem() -> None:
    problem_body = json.dumps(
        {
            "type": "about:blank",
            "title": "Too Many Requests",
            "status": 429,
            "detail": "Maximum concurrent SSE stream limit reached (50 clients).",
            "instance": "/api/v1/stream",
        }
    ).encode("utf-8")

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            429,
            content=problem_body,
            headers={"Content-Type": "application/problem+json"},
            request=request,
        )

    async with httpx.AsyncClient(
        base_url="http://offline.test",
        transport=httpx.MockTransport(handler),
    ) as client:
        adapter = SseStreamEngineAdapter(client=client)
        with pytest.raises(TransportHttpError) as exc_info:
            async for _ in adapter.open_stream("/api/v1/stream"):
                pass

    err = exc_info.value
    assert isinstance(err, TransportError)
    assert err.status_code == 429
    assert err.title == "Too Many Requests"
    assert "Maximum concurrent SSE stream limit reached" in err.detail
    assert isinstance(err.problem, ProblemDetailsDTO)


@pytest.mark.asyncio
async def test_sse_stream_non_json_error_raises_transport_http_error_with_none_problem() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(502, content=b"Bad Gateway", request=request)

    async with httpx.AsyncClient(
        base_url="http://offline.test",
        transport=httpx.MockTransport(handler),
    ) as client:
        adapter = SseStreamEngineAdapter(client=client)
        with pytest.raises(TransportHttpError) as exc_info:
            async for _ in adapter.open_stream("/api/v1/stream"):
                pass

    assert exc_info.value.status_code == 502
    assert exc_info.value.problem is None
