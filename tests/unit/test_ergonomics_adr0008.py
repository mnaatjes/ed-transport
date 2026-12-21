"""Unit tests for ADR 0008 generic transport client ergonomics."""

from __future__ import annotations

import asyncio
import json

import pytest

from ed_transport.adapters.driving.client import AsyncTransportClient, TransportClient
from ed_transport.core.domain.exceptions import (
    DomainValidationError,
    TransportError,
)
from ed_transport.core.ports.dto.transport_dto import HttpRequestDTO, HttpResponseDTO


class _FakeSyncTransport:
    def __init__(self) -> None:
        self.last_request: HttpRequestDTO | None = None

    def send(self, request: HttpRequestDTO) -> HttpResponseDTO:
        self.last_request = request
        return HttpResponseDTO(status_code=200, headers={}, body=b'{"ok": true}')


class _FakeAsyncTransport:
    def __init__(self) -> None:
        self.last_request: HttpRequestDTO | None = None

    async def send_async(self, request: HttpRequestDTO) -> HttpResponseDTO:
        self.last_request = request
        return HttpResponseDTO(status_code=200, headers={}, body=b'{"ok": true}')


def test_http_response_dto_json_and_raise_for_status() -> None:
    ok_resp = HttpResponseDTO(status_code=200, headers={}, body=b'{"hello": "world"}')
    assert ok_resp.json() == {"hello": "world"}
    ok_resp.raise_for_status()

    empty_resp = HttpResponseDTO(status_code=204, headers={}, body=b"")
    with pytest.raises(DomainValidationError, match="empty response body"):
        empty_resp.json()

    bad_json = HttpResponseDTO(status_code=200, headers={}, body=b"{not-json")
    with pytest.raises(DomainValidationError, match="Invalid JSON"):
        bad_json.json()

    timeout_resp = HttpResponseDTO(status_code=408, headers={}, body=b"timeout")
    with pytest.raises(TransportError, match="408"):
        timeout_resp.raise_for_status()

    err_resp = HttpResponseDTO(status_code=503, headers={}, body=b"unavailable")
    with pytest.raises(TransportError):
        err_resp.raise_for_status()


def test_sync_client_json_default_headers_and_params() -> None:
    fake = _FakeSyncTransport()
    client = TransportClient(
        transport_port=fake,
        default_headers={"User-Agent": "EDCD-Fleet/1.0", "X-Api-Key": "secret"},
    )
    res = client.post(
        "https://example.com/api",
        json={"event": "FSDJump"},
        headers={"user-agent": "Override/2.0"},
        params={"limit": 10},
    )
    assert res.json() == {"ok": True}
    assert fake.last_request is not None
    assert fake.last_request.url == "https://example.com/api?limit=10"
    assert fake.last_request.headers["user-agent"] == "Override/2.0"
    assert fake.last_request.headers["X-Api-Key"] == "secret"
    assert fake.last_request.headers["Content-Type"] == "application/json"
    assert json.loads(fake.last_request.body.decode("utf-8")) == {"event": "FSDJump"}

    with pytest.raises(DomainValidationError, match="both 'body' and 'json'"):
        client.post("https://example.com/api", body=b"raw", json={"a": 1})


def test_async_client_json_and_default_headers() -> None:
    fake = _FakeAsyncTransport()
    client = AsyncTransportClient(
        transport_port=fake,
        default_headers={"Authorization": "Bearer tok"},
    )
    res = asyncio.run(client.post_async("https://example.com/v1", json={"ping": 1}))
    assert res.json() == {"ok": True}
    assert fake.last_request is not None
    assert fake.last_request.headers["Authorization"] == "Bearer tok"
    assert fake.last_request.headers["Content-Type"] == "application/json"
