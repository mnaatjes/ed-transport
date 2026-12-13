"""Unit tests verifying optional default_headers encapsulation on transport factories (ADR 0007)."""

from __future__ import annotations

import pytest

from ed_transport.adapters.driven.engine.httpx_engine import (
    HttpxAsyncEngineAdapter,
    HttpxSyncEngineAdapter,
)
from ed_transport.adapters.driven.stream.sse_stream import SseStreamEngineAdapter
from ed_transport.bootstrap.client_factory import (
    create_async_transport_client,
    create_transport_client,
)


def test_sync_adapter_and_factory_apply_default_headers() -> None:
    adapter = HttpxSyncEngineAdapter(
        default_headers={"X-API-Key": "secret-123", "Authorization": "Bearer secret-123"}
    )
    try:
        assert adapter._owns_client is True
        assert adapter._client.headers["x-api-key"] == "secret-123"
        assert adapter._client.headers["authorization"] == "Bearer secret-123"
    finally:
        adapter.close()

    client = create_transport_client(default_headers={"X-API-Key": "factory-key"})
    try:
        assert not client.is_closed
    finally:
        client.close()


def test_sync_adapter_omits_auth_headers_when_none() -> None:
    adapter = HttpxSyncEngineAdapter(default_headers=None)
    try:
        assert "x-api-key" not in adapter._client.headers
        assert "authorization" not in adapter._client.headers
    finally:
        adapter.close()


@pytest.mark.asyncio
async def test_async_adapters_and_factory_apply_default_headers() -> None:
    http_adapter = HttpxAsyncEngineAdapter(
        default_headers={"X-API-Key": "async-key", "Authorization": "Bearer async-key"}
    )
    sse_adapter = SseStreamEngineAdapter(
        default_headers={"X-API-Key": "sse-key", "Authorization": "Bearer sse-key"}
    )
    try:
        assert http_adapter._owns_client is True
        assert http_adapter._client.headers["x-api-key"] == "async-key"
        assert sse_adapter._owns_client is True
        assert sse_adapter._client.headers["x-api-key"] == "sse-key"
        assert sse_adapter._client.headers["authorization"] == "Bearer sse-key"
    finally:
        await http_adapter.aclose()
        await sse_adapter.aclose()

    client = create_async_transport_client(default_headers={"X-API-Key": "async-factory"})
    try:
        assert not client.is_closed
    finally:
        await client.aclose()
