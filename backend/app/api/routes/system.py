from fastapi import APIRouter

from app.api.dependencies import ConnDep
from app.repositories.crawl import CrawlQueue
from app.repositories.index import IndexRepository
from app.schemas.common import Health
from app.schemas.crawl import Stats

router = APIRouter(tags=["system"])


@router.get("/health", response_model=Health)
def health(conn: ConnDep) -> Health:
    conn.execute("SELECT 1")
    return Health(status="ok")


@router.get("/stats", response_model=Stats)
def stats(conn: ConnDep) -> Stats:
    index = IndexRepository(conn)
    return Stats(
        sites=conn.execute("SELECT COUNT(*) FROM sites").fetchone()[0],
        pages=index.doc_count(),
        indexed_terms=index.term_count(),
        queue=CrawlQueue(conn).status_counts(),
    )
