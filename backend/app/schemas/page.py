from pydantic import BaseModel, Field

from app.schemas.common import Strict


class PageCreate(Strict):
    site_id: int = Field(ge=1)
    url: str = Field(min_length=1, max_length=2048)
    title: str = Field(default="", max_length=300)
    description: str = Field(default="", max_length=500)
    text: str = Field(default="", max_length=200_000)


class PageUpdate(Strict):
    title: str | None = Field(default=None, max_length=300)
    description: str | None = Field(default=None, max_length=500)
    text: str | None = Field(default=None, max_length=200_000)


class PageRead(BaseModel):
    id: int
    site_id: int
    url: str
    title: str
    description: str
    content_hash: str | None
    status_code: int | None
    doc_length: int
    crawled_at: str | None
    created_at: str
    updated_at: str


class PageDetail(PageRead):
    text: str
