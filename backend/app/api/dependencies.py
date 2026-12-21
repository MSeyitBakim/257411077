import sqlite3
from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends, Query, Request

from app.core.config import Settings
from app.db.session import connect
from app.repositories.crawl import CrawlQueue
from app.services.bloom import SeenUrlFilter
from app.services.crawler.jobs import CrawlJobService
from app.services.pages import PageService
from app.services.search.query import QueryAnalyzer
from app.services.search.service import SearchService
from app.services.sites import SiteService
from app.services.tags import TagService


def get_settings(request: Request) -> Settings:
    return request.app.state.settings  # type: ignore[no-any-return]


SettingsDep = Annotated[Settings, Depends(get_settings)]


def get_conn(settings: SettingsDep) -> Iterator[sqlite3.Connection]:
    conn = connect(settings.database_path)
    try:
        yield conn
    finally:
        conn.close()


ConnDep = Annotated[sqlite3.Connection, Depends(get_conn)]


def get_analyzer(request: Request) -> QueryAnalyzer:
    return request.app.state.analyzer  # type: ignore[no-any-return]


def site_service(conn: ConnDep) -> SiteService:
    return SiteService(conn)


def tag_service(conn: ConnDep) -> TagService:
    return TagService(conn)


def page_service(conn: ConnDep, settings: SettingsDep) -> PageService:
    return PageService(conn, settings)


def search_service(
    conn: ConnDep, settings: SettingsDep, analyzer: Annotated[QueryAnalyzer, Depends(get_analyzer)]
) -> SearchService:
    return SearchService(conn, settings, analyzer)


def crawl_job_service(conn: ConnDep, settings: SettingsDep) -> CrawlJobService:
    queue = CrawlQueue(
        conn, max_attempts=settings.crawl_max_attempts, retry_base_s=settings.crawl_retry_base_s,
        lease_s=settings.crawl_lease_s, seen=SeenUrlFilter(),
    )
    return CrawlJobService(conn, queue)


class PageParams:
    def __init__(
        self,
        page: Annotated[int, Query(ge=1, le=10_000)] = 1,
        limit: Annotated[int, Query(ge=1, le=100)] = 20,
    ) -> None:
        self.page, self.limit = page, limit


Pagination = Annotated[PageParams, Depends()]
