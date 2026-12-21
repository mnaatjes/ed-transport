---
title: "RFC 0001: PEP 561 Typing Marker & Client Factory Header Parity Gaps"
tags: ["rfc", "gaps", "typing", "ergonomics", "ed-transport"]
created_at: "2026-12-21"
last_updated_at: "2026-12-21"
status: "draft"
---

# RFC 0001: PEP 561 Typing Marker & Client Factory Header Parity Gaps

## 1. Context & Problem Statement

`ed-transport` (`v0.3.0`) fulfills all four core use-cases (`UC-01` through `UC-04`) and ADR 0008 ergonomics. Two minor polish gaps remain for downstream fleet consumers (`ed-connector`, `ed-event-client`).

## 2. Identified Gaps

1. **PEP 561 `py.typed` Marker:**
   * `src/ed_transport/py.typed` is missing, causing `mypy` in downstream packages (`ed-connector`) to emit `import-untyped` unless suppressed with `# type: ignore[import-untyped]`.
2. **Client Factory `default_headers` Facade Parity:**
   * `create_transport_client()` and `create_async_transport_client()` in `src/ed_transport/bootstrap/client_factory.py` pass `default_headers` to `HttpxSyncEngineAdapter` / `HttpxAsyncEngineAdapter`, but do not forward `default_headers` to `TransportClient` / `AsyncTransportClient`, leaving `client.default_headers` empty on factory-constructed clients.
