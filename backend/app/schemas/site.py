from pydantic import BaseModel, Field, field_validator

from app.schemas.common import Strict

TagTitle = str


def _check_tags(tags: list[str] | None) -> list[str] | None:
    if tags is None:
        return None
    for tag in tags:
        if not 1 <= len(tag.strip()) <= 50:
            raise ValueError("each tag must be 1-50 characters")
    return tags


class SiteCreate(Strict):
    title: str = Field(min_length=1, max_length=200)
    main_url: str = Field(min_length=1, max_length=2048)
    description: str = Field(default="", max_length=2000)
    tags: list[TagTitle] = Field(default_factory=list, max_length=20)

    @field_validator("tags")
    @classmethod
    def validate_tags(cls, tags):
        return _check_tags(tags)


class SiteUpdate(Strict):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    main_url: str | None = Field(default=None, min_length=1, max_length=2048)
    description: str | None = Field(default=None, max_length=2000)
    tags: list[TagTitle] | None = Field(default=None, max_length=20)

    @field_validator("tags")
    @classmethod
    def validate_tags(cls, tags):
        return _check_tags(tags)


class SiteRead(BaseModel):
    id: int
    title: str
    main_url: str
    base_domain: str
    description: str
    tags: list[str]
    created_at: str
    updated_at: str
