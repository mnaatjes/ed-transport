# ed-transport

[![Version](https://img.shields.io/badge/version-v0.3.0-blue.svg)](CHANGELOG.md)

Resilient, model-agnostic Hexagonal HTTP transport, rate-limiting, offline spooling, and SSE telemetry streaming library for the *Elite Dangerous* package fleet (`ed-connectors`, `ed-event-client`).

## Capabilities

* **Sync & Async Facades:** `TransportClient` and `AsyncTransportClient` via `create_transport_client()` / `create_async_transport_client()`.
* **Ergonomic HTTP Dispatch (ADR 0008):** `json=` request serialization, `params=` query encoding, `default_headers`, `response.json()`, and `response.raise_for_status()`.
* **Resilience Policies:** Token-bucket rate limiting (`RateLimitConfig`), exponential backoff with jitter (`RetryConfig`), and RFC 7807 `ProblemDetailsDTO` / `TransportHttpError` parsing.
* **Offline Spooling:** Bounded request buffering (`SpoolConfig`, `send_buffered` / `drain_spool`).
* **SSE Telemetry Streaming:** `AsyncTransportClient.open_stream()` yielding `RawStreamEventDTO` frames.

## Quickstart

```python
from ed_transport import create_transport_client

with create_transport_client(default_headers={"User-Agent": "EDCD-Fleet/1.0"}) as client:
    resp = client.post(
        "https://example.com/api/v1",
        json={"event": "FSDJump"},
        params={"format": "json"},
    )
    resp.raise_for_status()
    payload = resp.json()
```

## Architectural Governance

* `src/ed_transport/core/` has **zero** external infrastructure or Elite Dangerous domain-model dependencies (`ed-models`, `ed-translator`).
* Hexagonal boundaries are enforced deterministically via `.importlinter`, `mypy`, and `tests/architecture/test_boundaries.py`.

## Verification & Diagnostics

```bash
# Run full quality & boundary verification gates
uv run python scripts/verify.py

# Probe a live ed-telemetry host (REST health + SSE stream)
uv run python scripts/probe_live_telemetry.py --host 192.168.1.214 --port 8080 --mode both
```

## Documentation

* **Agent Manifest:** [AGENTS.md](AGENTS.md)
* **API Reference:** [docs/reference/transport_client.md](docs/reference/transport_client.md)
* **Configuration Reference:** [docs/reference/configuration.md](docs/reference/configuration.md)
* **Architecture & ADRs:** [architecture/adr/](architecture/adr/)
