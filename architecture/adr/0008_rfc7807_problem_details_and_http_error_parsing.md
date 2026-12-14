---
title: "ADR 0008: RFC 7807 Problem Details DTO and Structured SSE/HTTP Error Parsing"
tags: ["architecture", "adr", "madr", "rfc7807", "problem-details", "ed-transport"]
created_at: "2026-12-14"
last_updated_at: "2026-12-14"
status: "accepted"
---

# ADR 0008: RFC 7807 Problem Details DTO and Structured SSE/HTTP Error Parsing

- **Status:** `accepted`
- **Date:** 2026-12-14
- **Deciders:** Repository Owner (`mnaatjes`), Engineering Architecture Agent
- **Target Release:** `v0.3.0`
- **Related Documents:**
  - `architecture/adr/0004_error_handling_architecture_and_boundary_enforcement.md`
  - `architecture/adr/0007_default_headers_client_factory_encapsulation.md`

---

## 1. Context and Problem Statement

`ed-telemetry` (`v1.0.7`) returns structured **RFC 7807 Problem Details** (`Content-Type: application/problem+json`) on all HTTP error responses (`401 Unauthorized`, `404 Not Found`, `429 Too Many Requests`, `500 Internal Server Error`), carrying `{type, title, status, detail, instance}`.

Currently, `SseStreamEngineAdapter.open_stream()` (`src/ed_transport/adapters/driven/stream/sse_stream.py:45-48`) discards the response body on non-200 status codes and raises a bare `TransportError("SSE stream endpoint returned non-200 status: 429")`. Downstream clients (`ed-client-core`, `ed-event-client`, `ed-state-client`) lose the server's structured `title`, `detail`, and `instance` diagnostics unless they duplicate RFC 7807 parsing logic.

---

## 2. Decision Drivers

- **Single Canonical RFC 7807 Parser:** HTTP error-body parsing belongs strictly in `ed-transport` (the HTTP/SSE layer), never duplicated across `ed-client-core`, `ed-event-client`, or `ed-state-client`.
- **Hexagonal Purity:** The `ProblemDetailsDTO` and `TransportHttpError` exception live in `core/ports/dto/` and `core/domain/exceptions.py` (inheriting from `TransportError` / `DomainError`), with zero `httpx` coupling in `core/`.
- **Backward Compatibility:** `TransportHttpError` subclasses `TransportError` so existing callers catching `TransportError` continue working unchanged.

---

## 3. Considered Options

### Option 1: Add `ProblemDetailsDTO` + `TransportHttpError(TransportError, DomainError)` and Parse `application/problem+json` in `SseStreamEngineAdapter` (Recommended)

- Add frozen dataclass `ProblemDetailsDTO(type: str, title: str, status: int, detail: str = "", instance: str = "")` in `src/ed_transport/core/ports/dto/transport_dto.py` (with `__post_init__` status validation `100 <= status <= 599`).
- Add `TransportHttpError(TransportError, DomainError)` in `src/ed_transport/core/domain/exceptions.py` carrying `status_code: int`, `problem: ProblemDetailsDTO | None = None`, and a human-readable formatted message.
- Add a pure helper `parse_problem_details(status_code: int, body: bytes | str) -> ProblemDetailsDTO | None` in `src/ed_transport/adapters/driven/stream/sse_stream.py` (or shared adapter helper) invoked on non-200 SSE responses after `await response.aread()`.
- Re-export `ProblemDetailsDTO` and `TransportHttpError` from `ed_transport/__init__.py`.

### Option 2: Parse RFC 7807 Inside `ed-client-core` or `ed-event-client`

- **Rejected:** `SseStreamEngineAdapter` owns the `httpx` response stream; downstream packages never see the raw HTTP error body once `TransportError` is raised.

---

## 4. Decision Outcome

**Chosen Option:** **Option 1 — `ProblemDetailsDTO` + `TransportHttpError` in `ed-transport`.**

### Consequences

#### Positive Consequences
- **Rich Diagnostics Everywhere:** `429 Too Many Requests ("Maximum concurrent SSE stream limit reached (50 clients).")` and `401 Unauthorized` preserve full RFC 7807 context automatically for `ed-client-core`, `ed-event-client`, and `ed-state-client`.
- **Zero Breaking Changes:** Because `TransportHttpError` inherits from `TransportError`, all existing `except TransportError:` handlers remain compatible.

#### Negative Consequences
- **Non-200 Body Read on SSE Failure:** `SseStreamEngineAdapter` calls `await response.aread()` strictly on non-200 responses before raising `TransportHttpError` (bounded/small JSON error bodies only).

---

## 5. Implementation & Test Touchpoints (Upon Approval)

1. `src/ed_transport/core/ports/dto/transport_dto.py` *(Modify)* — Add frozen `ProblemDetailsDTO` with `__post_init__` validation.
2. `src/ed_transport/core/domain/exceptions.py` *(Modify)* — Add `TransportHttpError(TransportError, DomainError)` carrying `status_code` and optional `problem: ProblemDetailsDTO | None`.
3. `src/ed_transport/adapters/driven/stream/sse_stream.py` *(Modify)* — Read non-200 body, parse RFC 7807 JSON cleanly (falling back gracefully on non-JSON bodies), and raise `TransportHttpError`.
4. `src/ed_transport/__init__.py` *(Modify)* — Re-export `ProblemDetailsDTO` and `TransportHttpError`.
5. `tests/` *(Modify/Create)* — Add offline unit tests covering `401`/`429`/`500` RFC 7807 parsing and malformed-body fallback; verify `scripts/verify.py` passes and release `v0.3.0`.
