import sqlite3
from collections.abc import Callable
from datetime import datetime

from app.core.exceptions import ConflictError, NotFoundError
from app.core.netguard import check_literal_host
from app.core.timeutil import utcnow
from app.core.urls import base_domain, normalize_url
from app.db.session import transaction
from app.repositories.base import Record
from app.repositories.crawl import CrawlJobRepository, CrawlQueue


class CrawlJobService:
    def __init__(
        self, conn: sqlite3.Connection, queue: CrawlQueue, clock: Callable[[], datetime] = utcnow
    ) -> None:
        self._clock = clock
        self._conn = conn
        self._jobs = CrawlJobRepository(conn)
        self._queue = queue

    def create(self, url: str, max_pages: int, max_depth: int) -> Record:
        seed = normalize_url(url)
        check_literal_host(base_domain(seed))
        now = self._clock()
        with transaction(self._conn):
            job_id = self._jobs.create(seed, max_pages, max_depth, now)
            if not self._queue.enqueue_url(seed, now, job_id=job_id, depth=0, force=True):
                raise ConflictError("This URL is currently being crawled")
        return self.get(job_id)

    def get(self, job_id: int) -> Record:
        job = self._jobs.get(job_id)
        if job is None:
            raise NotFoundError(f"Crawl job {job_id} not found")
        return job

    def list_items(self, page: int, limit: int) -> tuple[list[Record], int]:
        return self._jobs.list_items(limit, (page - 1) * limit)
