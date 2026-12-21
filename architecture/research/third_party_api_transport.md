---
title: "Third-Party API Transport, Auth, & Rate-Limit Reference"
tags: ["research", "transport", "http", "eddn", "inara", "edsm", "spansh", "capi"]
created_at: "2026-12-21"
last_updated_at: "2026-12-21"
---

# Third-Party API Transport, Auth, & Rate-Limit Reference

Consolidated HTTP transport reference for `ed-transport` / `ed-connectors` (see `ed-translator/architecture/research/third_party_api_schemas.md` for payload schemas).

| Provider | Base URL / Endpoint | Auth Mechanism | Transport & Rate-Limit Notes |
| :--- | :--- | :--- | :--- |
| **EDDN** | `https://eddn.edcd.io:4430/upload/` | None (Software/Version header) | HTTPS POST; strict JSON Schema validation; exponential backoff on 429/5xx. |
| **Inara** | `https://inara.cz/inapi/v1/` | App API Key + Commander API Key | HTTPS POST batch (`events[]`); rate-limited per minute/hour. |
| **EDSM** | `https://www.edsm.net/` | Commander Name + API Key | HTTPS GET/POST; per-endpoint rate limits (`X-Rate-Limit-*` headers). |
| **Spansh** | `https://spansh.co.uk/api/` | None (public) | HTTPS GET/POST; async job polling (`/api/results/<job>`) for route queries. |
| **Frontier CAPI** | `https://companion.orerve.net/` | OAuth2 Bearer Token | HTTPS GET; strict token refresh & 429/503 backoff. |
