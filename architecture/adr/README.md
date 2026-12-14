---
title: "Architectural Decision Records Governance and Index"
tags: ["architecture", "adr", "decisions", "governance"]
created_at: "2026-10-28"
last_updated_at: "2026-10-28"
---

# Architectural Decision Records Governance and Index

Governed by Markdown Architectural Decision Records (MADR 3.0).

---

## 1. Principles & Quality Gates

1. **Immutable Historical Snapshot:** Once accepted and committed, an ADR's decision text is never rewritten or deleted.
2. **Supersedence Rule:** When requirements or architectural direction changes, author a new ADR that explicitly supersedes the prior record.
3. **Traceability:** Every major architectural decision must link to relevant upstream use cases or risk items.

---

## 2. Decision Log

| Number | Title | Status | Date |
| :---: | :--- | :---: | :---: |
| **0001** | [ADR 0001: Scope and Boundary Enforcement Mechanisms](0001_scope_and_boundary_enforcement_mechanisms.md) | **accepted** | 2026-10-28 |
| **0002** | [ADR 0002: Driving Adapter Facade Definition and API Surface](0002_driving_adapter_facade_definition.md) | **accepted** | 2026-10-28 |
| **0003** | [ADR 0003: Shared Library Logging Architecture and Boundary Enforcement](0003_shared_library_logging_architecture_and_boundary_enforcement.md) | **accepted** | 2026-10-28 |
| **0004** | [ADR 0004: Error Handling Architecture and Boundary Enforcement](0004_error_handling_architecture_and_boundary_enforcement.md) | **accepted** | 2026-10-28 |
| **0005** | [ADR 0005: Hexagonal Architecture Component Inventory and Implementation Roadmap](0005_hexagonal_architecture_implementation_roadmap.md) | **accepted** | 2026-10-28 |
| **0007** | [ADR 0007: Optional default_headers Parameter on Transport Client Factories](0007_default_headers_client_factory_encapsulation.md) | **accepted** | 2026-12-13 |
| **0008** | [ADR 0008: RFC 7807 Problem Details DTO and Structured SSE/HTTP Error Parsing](0008_rfc7807_problem_details_and_http_error_parsing.md) | **accepted** | 2026-12-14 |
