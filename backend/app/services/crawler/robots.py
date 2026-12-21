"""robots.txt handling (RFC 9309 semantics).

2xx -> parse and cache; 4xx -> no robots file, allow everything; 5xx, network failure or a
blocked destination -> treat as unreachable and disallow everything until the short error TTL
expires. Each origin (scheme://host[:port]) has its own cache entry in the database.
"""

import sqlite3
from datetime import datetime
from typing import Protocol
from urllib.robotparser import RobotFileParser

from app.core.config import Settings
from app.core.timeutil import after, to_iso
from app.core.urls import origin_of
from app.repositories.robots import RobotsRepository
from app.services.crawler.models import FetchedPage, FetchError

PRODUCT_TOKEN = "SearchEngineBot"
_MAX_ROBOTS_BYTES = 500 * 1024
_MAX_CRAWL_DELAY_S = 30.0


class RawFetcher(Protocol):
    async def fetch_raw(self, url: str) -> FetchedPage: ...


class RobotsPolicy:
    def __init__(self, body: str, *, unreachable: bool = False, allow_all: bool = False) -> None:
        self._unreachable = unreachable
        self._allow_all = allow_all
        self._parser = RobotFileParser()
        self._parser.parse(body.splitlines())

    def allowed(self, url: str) -> bool:
        if self._unreachable:
            return False
        if self._allow_all:
            return True
        return self._parser.can_fetch(PRODUCT_TOKEN, url)

    @property
    def crawl_delay(self) -> float | None:
        if self._unreachable or self._allow_all:
            return None
        delay = self._parser.crawl_delay(PRODUCT_TOKEN)
        return None if delay is None else min(float(delay), _MAX_CRAWL_DELAY_S)


class RobotsService:
    def __init__(self, conn: sqlite3.Connection, fetcher: RawFetcher, settings: Settings) -> None:
        self._repo = RobotsRepository(conn)
        self._fetcher = fetcher
        self._settings = settings

    async def policy_for(self, url: str, now: datetime) -> RobotsPolicy:
        origin = origin_of(url)
        cached = self._repo.get_valid(origin, to_iso(now))
        if cached is None:
            cached = await self._refresh(origin, now)
        return RobotsPolicy(
            cached["body"],
            unreachable=bool(cached["unreachable"]),
            allow_all=cached["status_code"] is not None and 400 <= cached["status_code"] < 500,
        )

    async def _refresh(self, origin: str, now: datetime) -> dict[str, object]:
        status: int | None
        body, unreachable = "", False
        try:
            page = await self._fetcher.fetch_raw(f"{origin}/robots.txt")
            status = page.status_code
            if 200 <= status < 300:
                body = page.body[:_MAX_ROBOTS_BYTES]
            elif status >= 500:
                unreachable = True
        except FetchError:
            status, unreachable = None, True
        ttl = self._settings.robots_error_ttl_s if unreachable else self._settings.robots_ttl_s
        self._repo.put(origin, status, body, unreachable, to_iso(now), to_iso(after(now, ttl)))
        return {"status_code": status, "body": body, "unreachable": unreachable}
