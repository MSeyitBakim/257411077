from pydantic import BaseModel


class SiteSummary(BaseModel):
    id: int
    title: str
    base_domain: str
    tags: list[str]


class SearchResultItem(BaseModel):
    url: str
    title: str
    description: str
    snippet: str
    score: float
    site: SiteSummary


class SearchResponse(BaseModel):
    query: str
    items: list[SearchResultItem]
    total: int
    page: int
    limit: int
