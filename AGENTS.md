# AGENTS.md — `ed-transport`

Model-agnostic, hexagonal HTTP transport, rate-limiting, retry/backoff, offline spooling, and SSE telemetry streaming library for the *Elite Dangerous* package fleet (`ed-connectors`, `ed-event-client`).

## 1. Runtime Facade (`src/ed_transport/`)

* **Import:** `from ed_transport import AsyncTransportClient, TransportClient, create_async_transport_client, create_transport_client`
* **Instantiate:**
  * Sync: `with create_transport_client(default_headers=...) as client:`
  * Async: `async with create_async_transport_client(default_headers=...) as client:`
* **HTTP Methods:**
  * Sync: `client.get(url, *, headers=..., params=..., timeout=...)`, `client.post(url, *, body=..., json=..., headers=..., params=..., timeout=...)`, `put()`, `delete()`, `send(HttpRequestDTO)`
  * Async: `get_async(...)`, `post_async(...)`, `put_async(...)`, `delete_async(...)`, `send_async(HttpRequestDTO)`
  * Ergonomics (ADR 0008): `json=` auto-serializes dicts to UTF-8 + `Content-Type: application/json` (mutually exclusive with `body=`); `resp.raise_for_status()` raises `TransportError` on `4xx`/`5xx`; `resp.json()` parses JSON response bytes (`DomainValidationError` on empty/invalid JSON).
* **Offline Spooling & Streaming:**
  * Spool: `send_buffered(...)` / `send_buffered_async(...)`, `drain_spool(batch_size=50)` / `drain_spool_async(batch_size=50)`
  * SSE Stream: `async for event in client.open_stream(endpoint="/api/v1/stream", topic=...):` yielding `RawStreamEventDTO`

## 2. Operational Scripts (`scripts/`)

* **Quality Gate:** `uv run python scripts/verify.py` (`pre-commit`, `lint-imports`, `mypy`, `pytest`)
* **Live Telemetry Probe:** `uv run python scripts/probe_live_telemetry.py --host <ip> --port 8080 --mode both`

## 3. Architectural Invariants (Do Not Violate)

* **Zero Domain Knowledge (`UC-04`):** `ed-transport` never imports `ed-models`, `ed-translator`, or third-party API schemas; operates strictly on `dict`, `bytes`, `str`, and transport DTOs.
* **Hexagonal Boundaries:** Enforced by `.importlinter` (5 contracts) and `tests/architecture/test_boundaries.py` (`core/ports/` adheres to a strict standard-library import whitelist).
* **Docs Index:** See `docs/reference/transport_client.md` (API reference), `docs/reference/configuration.md` (`RateLimitConfig`, `RetryConfig`, `SpoolConfig`), and `architecture/adr/` (decisions).
