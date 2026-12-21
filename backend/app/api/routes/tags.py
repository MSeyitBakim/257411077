from typing import Annotated

from fastapi import APIRouter, Depends, Response, status

from app.api.dependencies import Pagination, tag_service
from app.schemas.common import Page
from app.schemas.tag import TagRead, TagWrite
from app.services.tags import TagService

router = APIRouter(prefix="/tags", tags=["tags"])
Service = Annotated[TagService, Depends(tag_service)]


@router.get("", response_model=Page[TagRead])
def list_tags(service: Service, pagination: Pagination) -> Page[TagRead]:
    items, total = service.list_items(pagination.page, pagination.limit)
    return Page(items=items, total=total, page=pagination.page, limit=pagination.limit)


@router.post("", response_model=TagRead, status_code=status.HTTP_201_CREATED)
def create_tag(body: TagWrite, service: Service) -> dict:
    return service.create(body.title)


@router.get("/{tag_id}", response_model=TagRead)
def get_tag(tag_id: int, service: Service) -> dict:
    return service.get(tag_id)


@router.patch("/{tag_id}", response_model=TagRead)
def rename_tag(tag_id: int, body: TagWrite, service: Service) -> dict:
    return service.rename(tag_id, body.title)


@router.delete("/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_tag(tag_id: int, service: Service) -> Response:
    service.delete(tag_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
