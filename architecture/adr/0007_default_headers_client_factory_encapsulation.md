---
title: "ADR 0007: Optional default_headers Parameter on Transport Client Factories"
adr_id: "ADR-0007"
status: "accepted"
authors: ["@mnaatjes"]
tags: ["architecture", "adr", "madr", "transport", "headers", "encapsulation", "httpx"]
created_at: "2026-12-13"
last_updated_at: "2026-12-13"
supersedes: []
---

# ADR 0007: Optional `default_headers` Parameter on Transport Client Factories

## 1. Context and Problem Statement

Downstream ingestion libraries (`ed-client-core`) and specialized telemetry clients (`ed-state-client`, `ed-event-client`) consume `ed-transport` via `create_transport_client()` and `create_async_transport_client()` to connect to `ed-telemetry` REST and SSE endpoints.

When `ed-telemetry` runs with API-key authentication enabled, clients must attach static default headers (`X-API-Key`, `Authorization: Bearer <key>`) to every outbound HTTP request and SSE stream connection. Currently, `create_transport_client()` and `create_async_transport_client()` do not expose a `default_headers` parameter—forcing downstream callers to import `httpx` directly and construct a custom `httpx.Client` / `httpx.AsyncClient` just to attach default headers. That breaks `ed-transport`'s Hexagonal encapsulation and forces downstream libraries to declare `httpx` as a direct PEP 508 dependency.

At the same time, local development and test environments frequently run `ed-telemetry` in no-key-required mode, so default headers must remain strictly optional (`None` by default).

---

## 2. Decision Drivers

1. **Preserve `httpx` Encapsulation:** Downstream packages must never need to `import httpx` merely to configure default HTTP/SSE headers.
2. **Zero-Friction No-Auth Mode:** Omitting `default_headers` (`None`) must send zero extra authentication headers, preserving backward compatibility and local no-key testing.
3. **Preserve Owned Resource Lifecycle:** Internally constructed `httpx.Client` / `httpx.AsyncClient` instances configured with `default_headers` must remain owned (`_owns_client = True`) so `close()` and `aclose()` release sockets deterministically.

---

## 3. Considered Options

1. **Option 1: Add Optional `default_headers: Mapping[str, str] | None = None` to Both Client Factories and Driven HTTP/SSE Adapters** *(Chosen)*
   - Accepts optional `default_headers` on `create_transport_client()`, `create_async_transport_client()`, `HttpxSyncEngineAdapter`, `HttpxAsyncEngineAdapter`, and `SseStreamEngineAdapter`.
   - Applies `headers=dict(default_headers)` when constructing internal `httpx` clients while keeping `_owns_client = client is None`.
2. **Option 2: Force Downstream Callers to Pass Pre-Built `httpx.AsyncClient(headers=...)`**
   - Rejected: leaks `httpx` across the `ed-transport` boundary and forces PEP 508 `httpx` dependencies into `ed-client-core`.

---

## 4. Decision Outcome

**Chosen Option:** **Option 1 — Optional `default_headers: Mapping[str, str] | None = None` on Client Factories and Driven Adapters.**

### Positive Consequences
- **Zero `httpx` Leakage:** `ed-client-core` wires `StreamConfig.api_key` cleanly through `create_async_transport_client(default_headers=...)` with zero `httpx` import.
- **100% Backward Compatible:** `default_headers=None` preserves exact existing behavior for no-auth local testing.
- **Deterministic Teardown:** `_owns_client` remains `True` when `client is None`, ensuring `close()` / `aclose()` close sockets cleanly.

### Negative Consequences
- **Ignored When Custom `httpx_client` Is Injected:** If a caller injects a pre-configured `httpx_client`, the caller retains full ownership of that client's headers; `default_headers` applies only to internally created `httpx` clients.

---

## 5. Validation & Touchpoints

1. `src/ed_transport/bootstrap/client_factory.py` — Add keyword-only `default_headers: Mapping[str, str] | None = None` to `create_transport_client()` and `create_async_transport_client()`.
2. `src/ed_transport/adapters/driven/engine/httpx_engine.py` — Accept `default_headers` in `HttpxSyncEngineAdapter` and `HttpxAsyncEngineAdapter`.
3. `src/ed_transport/adapters/driven/stream/sse_stream.py` — Accept `default_headers` in `SseStreamEngineAdapter`.
4. `tests/unit/test_default_headers.py` — Verify sync, async, and SSE default header injection and no-header default behavior.
