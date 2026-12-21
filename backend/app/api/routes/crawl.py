from typing import Annotated

from fastapi import APIRouter, Depends, Response, status

from app.api.dependencies import Pagination, crawl_job_service
from app.schemas.common import Page
from app.schemas.crawl import CrawlJobRead, CrawlRequest
from app.services.crawler.jobs import CrawlJobService

router = APIRouter(prefix="/crawl", tags=["crawl"])
Service = Annotated[CrawlJobService, Depends(crawl_job_service)]


@router.post("", response_model=CrawlJobRead, status_code=status.HTTP_202_ACCEPTED)
def start_crawl(body: CrawlRequest, service: Service, response: Response) -> dict:
    """Queue a crawl. The separate worker process (`python -m app.worker`) executes it."""
    job = service.create(body.url, body.max_pages, body.max_depth)
    response.headers["Location"] = f"/api/v1/crawl/jobs/{job['id']}"
    return job


@router.get("/jobs", response_model=Page[CrawlJobRead])
def list_jobs(service: Service, pagination: Pagination) -> Page[CrawlJobRead]:
    items, total = service.list_items(pagination.page, pagination.limit)
    return Page(items=items, total=total, page=pagination.page, limit=pagination.limit)


@router.get("/jobs/{job_id}", response_model=CrawlJobRead)
def get_job(job_id: int, service: Service) -> dict:
    return service.get(job_id)
