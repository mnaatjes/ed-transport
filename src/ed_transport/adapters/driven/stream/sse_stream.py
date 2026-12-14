"""Server-Sent Events (SSE) telemetry stream engine adapter."""

from __future__ import annotations

import json
from collections.abc import AsyncIterator, Mapping

import httpx

from ....core.domain.exceptions import (
    TransportConnectionError,
    TransportError,
    TransportHttpError,
    TransportTimeoutError,
)
from ....core.ports.driven.stream_engine_port import StreamEnginePort
from ....core.ports.dto.transport_dto import ProblemDetailsDTO, RawStreamEventDTO


def parse_problem_details(status_code: int, body: bytes | str) -> ProblemDetailsDTO | None:
    """Parse an RFC 7807 JSON error body into ProblemDetailsDTO, or return None if invalid."""
    try:
        raw_text = body.decode("utf-8", errors="replace") if isinstance(body, bytes) else body
        parsed = json.loads(raw_text)
    except (ValueError, TypeError):
        return None
    if not isinstance(parsed, dict):
        return None

    title = parsed.get("title")
    if not isinstance(title, str) or not title.strip():
        return None

    raw_status = parsed.get("status", status_code)
    status = raw_status if isinstance(raw_status, int) and 100 <= raw_status <= 599 else status_code
    detail = str(parsed.get("detail", "")) if parsed.get("detail") is not None else ""
    problem_type = str(parsed.get("type", "about:blank")) if parsed.get("type") else "about:blank"
    instance = str(parsed.get("instance", "")) if parsed.get("instance") is not None else ""

    return ProblemDetailsDTO(
        status=status,
        title=title.strip(),
        detail=detail,
        type=problem_type,
        instance=instance,
    )


class SseStreamEngineAdapter(StreamEnginePort):
    """Asynchronous HTTP SSE streaming engine parsing standard event frames."""

    def __init__(
        self,
        client: httpx.AsyncClient | None = None,
        *,
        default_headers: Mapping[str, str] | None = None,
    ) -> None:
        headers = dict(default_headers) if default_headers else None
        self._client = client or httpx.AsyncClient(timeout=None, headers=headers)
        self._owns_client = client is None

    async def open_stream(
        self, endpoint: str, topic: str | None = None
    ) -> AsyncIterator[RawStreamEventDTO]:
        """Streams chunked response lines, parsing SSE frames (event, data, id)."""
        headers = {
            "Accept": "text/event-stream",
            "Cache-Control": "no-cache",
        }
        params = {"topic": topic} if topic else {}

        try:
            async with self._client.stream(
                "GET", endpoint, headers=headers, params=params
            ) as response:
                if response.status_code != 200:
                    body = await response.aread()
                    problem = parse_problem_details(response.status_code, body)
                    raise TransportHttpError(
                        status_code=response.status_code,
                        endpoint=endpoint,
                        title=problem.title if problem is not None else "",
                        detail=problem.detail if problem is not None else "",
                        problem=problem,
                    )

                event_type = "message"
                data_lines: list[str] = []
                event_id: str | None = None

                async for line in response.aiter_lines():
                    line = line.strip()
                    if not line:
                        # Empty line marks end of event frame
                        if data_lines:
                            yield RawStreamEventDTO(
                                event_type=event_type,
                                data="\n".join(data_lines),
                                id=event_id,
                            )
                            event_type = "message"
                            data_lines = []
                            event_id = None
                        continue

                    if line.startswith(":"):
                        # SSE comment line, ignore
                        continue

                    if ":" in line:
                        field, value = line.split(":", 1)
                        value = value.lstrip()
                    else:
                        field, value = line, ""

                    if field == "event":
                        event_type = value
                    elif field == "data":
                        data_lines.append(value)
                    elif field == "id":
                        event_id = value

                # Flush any trailing event
                if data_lines:
                    yield RawStreamEventDTO(
                        event_type=event_type,
                        data="\n".join(data_lines),
                        id=event_id,
                    )

        except (httpx.ConnectTimeout, httpx.ReadTimeout) as err:
            raise TransportTimeoutError(endpoint=endpoint, timeout_seconds=0.0) from err
        except (httpx.ConnectError, httpx.NetworkError) as err:
            raise TransportConnectionError(endpoint=endpoint, details=str(err)) from err
        except httpx.HTTPError as err:
            raise TransportError(f"Stream connection failed for '{endpoint}': {err}") from err

    async def aclose(self) -> None:
        """Closes the underlying async client."""
        if self._owns_client:
            await self._client.aclose()
