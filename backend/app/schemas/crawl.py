from pydantic import BaseModel, Field

from app.schemas.common import Strict


class CrawlRequest(Strict):
    url: str = Field(min_length=1, max_length=2048)
    max_pages: int = Field(default=20, ge=1, le=500)
    max_depth: int = Field(default=1, ge=0, le=5)


class CrawlJobRead(BaseModel):
    id: int
    seed_url: str
    status: str
    max_pages: int
    max_depth: int
    pages_crawled: int
    pages_failed: int
    urls_pending: int
    urls_in_progress: int
    urls_done: int
    urls_failed: int
    error: str | None
    created_at: str
    started_at: str | None
    finished_at: str | None


class Stats(BaseModel):
    sites: int
    pages: int
    indexed_terms: int
    queue: dict[str, int]
