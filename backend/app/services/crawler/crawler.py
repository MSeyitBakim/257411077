import asyncio
import logging
import sqlite3
import time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from datetime import datetime
from typing import Protocol

from app.core.config import Settings
from app.core.exceptions import InvalidInputError
from app.core.timeutil import to_iso, utcnow
from app.core.urls import base_domain
from app.db.session import transaction
from app.repositories.base import Record
from app.repositories.crawl import CrawlJobRepository, CrawlQueue
from app.services.crawler.extractor import extract_page
from app.services.crawler.models import FetchedPage, FetchError
from app.services.crawler.robots import RobotsPolicy
from app.services.pages import PageService

log = logging.getLogger("crawler")


class PageFetcher(Protocol):
    async def fetch_page(self, url: str) -> FetchedPage: ...


class RobotsProvider(Protocol):
    async def policy_for(self, url: str, now: datetime) -> RobotsPolicy: ...


@dataclass(frozen=True, slots=True)
class CrawlOutcome:
    url: str
    status: str  # done | retry | failed
    error: str | None = None
    page_id: int | None = None
    links_enqueued: int = 0


class Crawler:
    """Processes claimed queue items: robots -> politeness delay -> fetch -> extract -> index ->
    enqueue same-host links. Only same-host links are followed, which bounds every crawl to the
    site it started on. No `await` occurs inside a database transaction."""

    def __init__(
        self,
        conn: sqlite3.Connection,
        settings: Settings,
        fetcher: PageFetcher,
        robots: RobotsProvider,
        queue: CrawlQueue,
        *,
        clock: Callable[[], datetime] = utcnow,
        sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
        monotonic: Callable[[], float] = time.monotonic,
    ) -> None:
        self._conn = conn
        self._settings = settings
        self._fetcher = fetcher
        self._robots = robots
        self._queue = queue
        self._jobs = CrawlJobRepository(conn)
        self._pages = PageService(conn, settings)
        self._clock, self._sleep, self._monotonic = clock, sleep, monotonic
        self._next_slot: dict[str, float] = {}
        self._host_locks: dict[str, asyncio.Lock] = {}

    async def process(self, item: Record) -> CrawlOutcome:
        url, job_id = item["url"], item["job_id"]
        if job_id is not None:
            self._start_job(job_id)
        try:
            policy = await self._robots.policy_for(url, self._clock())
            if not policy.allowed(url):
                return self._fail(item, "robots_disallowed", retry=False)
            await self._wait_for_slot(base_domain(url), policy.crawl_delay)
            fetched = await self._fetcher.fetch_page(url)
        except FetchError as exc:
            return self._fail(item, exc.reason, retry=exc.retryable, status_code=exc.status_code)
        except InvalidInputError as exc:
            return self._fail(item, exc.code, retry=False)

        page = extract_page(
            fetched.body, fetched.url, max_text_chars=self._settings.max_text_chars,
            max_links=self._settings.max_links_per_page,
        )
        now = self._clock()
        page_id = None
        with transaction(self._conn):
            if not page.noindex:
                page_id, _ = self._pages.save_crawled(
                    page.canonical_url or page.url, page.title, page.description, page.text,
                    fetched.status_code, to_iso(now),
                )
            self._queue.mark_crawled(item["id"], fetched.status_code, now)
            if job_id is not None:
                self._jobs.count_page(job_id, crawled=True)
            enqueued = self._enqueue_links(item, page.discovered_links, base_domain(url), now)
        self._finish_job_if_done(job_id)
        return CrawlOutcome(url, "done", page_id=page_id, links_enqueued=enqueued)

    def _enqueue_links(self, item: Record, links: list[str], host: str, now: datetime) -> int:
        job_id = item["job_id"]
        if job_id is None:
            return 0
        job = self._jobs.get(job_id)
        if job is None or item["depth"] >= job["max_depth"]:
            return 0
        room = job["max_pages"] - self._queue.count_for_job(job_id)
        if room <= 0:
            return 0
        same_host = [link for link in links if base_domain(link) == host]
        fresh = self._queue.filter_unseen(same_host)[:room]
        return sum(
            self._queue.enqueue_url(link, now, job_id=job_id, depth=item["depth"] + 1)
            for link in fresh
        )

    def _fail(
        self, item: Record, reason: str, *, retry: bool, status_code: int | None = None
    ) -> CrawlOutcome:
        now = self._clock()
        with transaction(self._conn):
            new_status = self._queue.mark_failed(
                item["id"], reason, now, retry=retry, status_code=status_code
            )
            if new_status == "failed" and item["job_id"] is not None:
                self._jobs.count_page(item["job_id"], crawled=False)
        log.warning("crawl failed", extra={"url": item["url"], "reason": reason, "outcome": new_status})
        self._finish_job_if_done(item["job_id"])
        return CrawlOutcome(item["url"], "retry" if new_status == "pending" else "failed", reason)

    def _start_job(self, job_id: int) -> None:
        job = self._jobs.get(job_id)
        if job and job["status"] == "queued":
            with transaction(self._conn):
                self._jobs.transition(job_id, "running", self._clock())

    def _finish_job_if_done(self, job_id: int | None) -> None:
        if job_id is None or self._jobs.outstanding_urls(job_id):
            return
        job = self._jobs.get(job_id)
        if job is None or job["status"] != "running":
            return
        ok = job["pages_crawled"] > 0
        with transaction(self._conn):
            self._jobs.transition(
                job_id, "completed" if ok else "failed", self._clock(),
                None if ok else self._jobs.last_error(job_id) or "no pages crawled",
            )

    async def _wait_for_slot(self, host: str, robots_delay: float | None) -> None:
        delay = max(self._settings.crawl_host_delay_s, robots_delay or 0.0)
        lock = self._host_locks.setdefault(host, asyncio.Lock())
        async with lock:
            wait = self._next_slot.get(host, 0.0) - self._monotonic()
            if wait > 0:
                await self._sleep(wait)
            self._next_slot[host] = self._monotonic() + delay
