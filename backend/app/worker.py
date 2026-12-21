"""Crawl worker: `python -m app.worker [--once]`.

Claims URLs from the SQLite queue and processes them with bounded concurrency. A crashed
worker's claims are picked up again once their lease expires, so no URL is lost.
"""

import argparse
import asyncio
import logging

import httpx

from app.core.config import Settings
from app.core.logging import configure_logging
from app.core.timeutil import utcnow
from app.db.migrate import apply_migrations
from app.db.session import open_connection
from app.repositories.crawl import CrawlQueue
from app.services.bloom import SeenUrlFilter
from app.services.crawler.crawler import Crawler
from app.services.crawler.fetcher import SafeFetcher
from app.services.crawler.robots import RobotsService

log = logging.getLogger("worker")


async def run(settings: Settings, *, once: bool, poll_interval: float) -> int:
    processed = 0
    with open_connection(settings.database_path) as conn:
        apply_migrations(conn)
        seen = SeenUrlFilter(
            settings.bloom_capacity, settings.bloom_error_rate, settings.bloom_enabled
        )
        queue = CrawlQueue(
            conn, max_attempts=settings.crawl_max_attempts, retry_base_s=settings.crawl_retry_base_s,
            lease_s=settings.crawl_lease_s, seen=seen,
        )
        queue.rebuild_seen_filter()
        limits = httpx.Limits(max_connections=settings.crawl_concurrency * 2)
        async with httpx.AsyncClient(
            timeout=httpx.Timeout(settings.crawl_timeout_s), limits=limits, follow_redirects=False
        ) as client:
            fetcher = SafeFetcher(client, settings)
            crawler = Crawler(conn, settings, fetcher, RobotsService(conn, fetcher, settings), queue)
            while True:
                batch = []
                while len(batch) < settings.crawl_concurrency:
                    item = queue.claim_next_url(utcnow())
                    if item is None:
                        break
                    batch.append(item)
                if not batch:
                    if once:
                        return processed
                    await asyncio.sleep(poll_interval)
                    continue
                for outcome in await asyncio.gather(*(crawler.process(i) for i in batch)):
                    processed += 1
                    log.info("processed", extra={"url": outcome.url, "outcome": outcome.status})


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the crawl worker")
    parser.add_argument("--once", action="store_true", help="exit when the queue has no due URLs")
    parser.add_argument("--poll-interval", type=float, default=2.0)
    args = parser.parse_args()
    settings = Settings.from_env()
    configure_logging(settings.log_level)
    try:
        asyncio.run(run(settings, once=args.once, poll_interval=args.poll_interval))
    except KeyboardInterrupt:
        log.info("worker stopped")


if __name__ == "__main__":
    main()
