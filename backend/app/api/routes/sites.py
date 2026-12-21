from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response, status

from app.api.dependencies import Pagination, site_service
from app.schemas.common import Page
from app.schemas.site import SiteCreate, SiteRead, SiteUpdate
from app.services.sites import SiteService

router = APIRouter(prefix="/sites", tags=["sites"])
Service = Annotated[SiteService, Depends(site_service)]


@router.get("", response_model=Page[SiteRead])
def list_sites(
    service: Service, pagination: Pagination, tag_id: Annotated[int | None, Query(ge=1)] = None
) -> Page[SiteRead]:
    items, total = service.list_items(pagination.page, pagination.limit, tag_id)
    return Page(items=items, total=total, page=pagination.page, limit=pagination.limit)


@router.post("", response_model=SiteRead, status_code=status.HTTP_201_CREATED)
def create_site(body: SiteCreate, service: Service, response: Response) -> dict:
    site = service.create(body.title, body.main_url, body.description, body.tags)
    response.headers["Location"] = f"/api/v1/sites/{site['id']}"
    return site


@router.get("/{site_id}", response_model=SiteRead)
def get_site(site_id: int, service: Service) -> dict:
    return service.get(site_id)


@router.patch("/{site_id}", response_model=SiteRead)
def update_site(site_id: int, body: SiteUpdate, service: Service) -> dict:
    return service.update(site_id, body.model_dump(exclude_none=True))


@router.delete("/{site_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_site(site_id: int, service: Service) -> Response:
    service.delete(site_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
