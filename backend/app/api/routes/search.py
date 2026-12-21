from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.api.dependencies import search_service
from app.schemas.search import SearchResponse, SearchResultItem, SiteSummary
from app.services.search.service import SearchService

router = APIRouter(tags=["search"])


@router.get("/search", response_model=SearchResponse)
def search(
    service: Annotated[SearchService, Depends(search_service)],
    q: Annotated[str, Query(min_length=1, max_length=500, description="Search query")],
    page: Annotated[int, Query(ge=1, le=1000)] = 1,
    limit: Annotated[int, Query(ge=1, le=50)] = 10,
) -> SearchResponse:
    result = service.search(q, page, limit)
    return SearchResponse(
        query=q,
        items=[
            SearchResultItem(
                url=h.url, title=h.title, description=h.description, snippet=h.snippet,
                score=h.score,
                site=SiteSummary(id=h.site_id, title=h.site_title, base_domain=h.base_domain, tags=h.tags),
            )
            for h in result.hits
        ],
        total=result.total, page=result.page, limit=result.limit,
    )
