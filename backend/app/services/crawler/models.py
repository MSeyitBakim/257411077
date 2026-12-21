from dataclasses import dataclass, field


class FetchError(Exception):
    """A fetch that failed. `retryable` decides between backoff and permanent failure."""

    def __init__(self, reason: str, *, retryable: bool, status_code: int | None = None) -> None:
        super().__init__(reason)
        self.reason = reason
        self.retryable = retryable
        self.status_code = status_code


@dataclass(frozen=True, slots=True)
class FetchedPage:
    url: str
    status_code: int
    content_type: str
    body: str


@dataclass(frozen=True, slots=True)
class ExtractedPage:
    url: str
    title: str
    description: str
    text: str
    discovered_links: list[str] = field(default_factory=list)
    canonical_url: str | None = None
    language: str | None = None
    noindex: bool = False
    nofollow: bool = False
