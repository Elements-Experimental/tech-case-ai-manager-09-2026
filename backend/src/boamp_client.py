import logging
from datetime import date, timedelta

import httpx

from .config import (
    BOAMP_CONNECT_TIMEOUT,
    BOAMP_FIELDS,
    BOAMP_RESPONSE_TIMEOUT,
    BOAMP_URL,
    CANDIDATE_LIMIT,
    LOOKBACK_DAYS,
)

logger = logging.getLogger(__name__)

PAGE_SIZE = 100


class BOAMPTimeoutError(Exception):
    pass


class BOAMPUpstreamError(Exception):
    def __init__(self, status_code: int, message: str):
        self.status_code = status_code
        super().__init__(message)


async def fetch_candidates(
    published_since: date | None = None,
    limit: int | None = None,
) -> list[dict]:
    effective_limit = min(limit or CANDIDATE_LIMIT, CANDIDATE_LIMIT)
    today = date.today()
    since = published_since or (today - timedelta(days=LOOKBACK_DAYS))

    where_clauses = [
        f"datelimitereponse > date'{today.isoformat()}'",
        f"dateparution >= date'{since.isoformat()}'",
    ]
    where = " AND ".join(where_clauses)

    timeout = httpx.Timeout(
        connect=BOAMP_CONNECT_TIMEOUT,
        read=BOAMP_RESPONSE_TIMEOUT,
        write=5.0,
        pool=5.0,
    )

    records: list[dict] = []
    offset = 0

    async with httpx.AsyncClient(timeout=timeout) as client:
        while len(records) < effective_limit:
            batch_size = min(PAGE_SIZE, effective_limit - len(records))
            params = {
                "where": where,
                "select": BOAMP_FIELDS,
                "order_by": "dateparution desc",
                "limit": batch_size,
                "offset": offset,
            }
            try:
                response = await client.get(BOAMP_URL, params=params)
            except httpx.TimeoutException as exc:
                raise BOAMPTimeoutError(f"BOAMP timeout after {BOAMP_RESPONSE_TIMEOUT}s") from exc
            except httpx.RequestError as exc:
                raise BOAMPUpstreamError(0, f"BOAMP connection error: {exc}") from exc

            if response.status_code != 200:
                raise BOAMPUpstreamError(
                    response.status_code,
                    f"BOAMP returned HTTP {response.status_code}",
                )

            try:
                body = response.json()
            except Exception as exc:
                raise BOAMPUpstreamError(200, "BOAMP response is not valid JSON") from exc

            batch = body.get("results", [])
            if not batch:
                break

            records.extend(batch)
            offset += len(batch)

            total_count = body.get("total_count", 0)
            if offset >= total_count:
                break

    logger.info("Fetched %d candidate records from BOAMP", len(records))
    return records
