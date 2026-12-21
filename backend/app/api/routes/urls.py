from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response, status

from app.api.dependencies import Pagination, page_service
from app.schemas.common import Page
from app.schemas.page import PageCreate, PageDetail, PageRead, PageUpdate
from app.services.pages import PageService

router = APIRouter(prefix="/urls", tags=["urls"])
Service = Annotated[PageService, Depends(page_service)]


@router.get("", response_model=Page[PageRead])
def list_urls(
    service: Service, pagination: Pagination, site_id: Annotated[int | None, Query(ge=1)] = None
) -> Page[PageRead]:
    items, total = service.list_items(pagination.page, pagination.limit, site_id)
    return Page(items=items, total=total, page=pagination.page, limit=pagination.limit)


@router.post("", response_model=PageDetail, status_code=status.HTTP_201_CREATED)
def create_url(body: PageCreate, service: Service) -> dict:
    return service.create(body.site_id, body.url, body.title, body.description, body.text)


@router.get("/{page_id}", response_model=PageDetail)
def get_url(page_id: int, service: Service) -> dict:
    return service.get(page_id)


@router.patch("/{page_id}", response_model=PageDetail)
def update_url(page_id: int, body: PageUpdate, service: Service) -> dict:
    return service.update(page_id, body.model_dump(exclude_unset=True, exclude_none=True))


@router.delete("/{page_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_url(page_id: int, service: Service) -> Response:
    service.delete(page_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
