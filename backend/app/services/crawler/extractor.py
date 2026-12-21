from bs4 import BeautifulSoup
from bs4.element import Tag

from app.core.exceptions import InvalidInputError
from app.core.urls import base_domain, normalize_url
from app.services.crawler.models import ExtractedPage

_REMOVED = ("script", "style", "template", "noscript", "svg", "iframe", "canvas", "head")
_SKIP_HREF = ("javascript:", "mailto:", "tel:", "data:", "#")


def _meta(soup: BeautifulSoup, **attrs: str) -> str:
    tag = soup.find("meta", attrs=attrs)
    value = tag.get("content") if isinstance(tag, Tag) else None
    return " ".join(str(value).split()) if value else ""


def extract_page(
    html: str, url: str, *, max_text_chars: int = 200_000, max_links: int = 500
) -> ExtractedPage:
    soup = BeautifulSoup(html, "html.parser")

    robots = _meta(soup, name="robots").lower()
    noindex, nofollow = "noindex" in robots, "nofollow" in robots

    title = " ".join(soup.title.get_text(" ").split()) if soup.title else ""
    title = title or _meta(soup, property="og:title")
    if not title and (h1 := soup.find("h1")):
        title = " ".join(h1.get_text(" ").split())
    description = _meta(soup, name="description") or _meta(soup, property="og:description")

    canonical = None
    link = soup.find("link", rel="canonical")
    if isinstance(link, Tag) and link.get("href"):
        try:
            candidate = normalize_url(str(link["href"]), base=url)
            if base_domain(candidate) == base_domain(url):  # never trust cross-host canonicals
                canonical = candidate
        except InvalidInputError:
            pass

    links: list[str] = []
    seen: set[str] = set()
    if not nofollow:
        for anchor in soup.find_all("a", href=True):
            href = str(anchor["href"]).strip()
            if not href or href.lower().startswith(_SKIP_HREF):
                continue
            try:
                absolute = normalize_url(href, base=url)
            except InvalidInputError:
                continue
            if absolute not in seen:
                seen.add(absolute)
                links.append(absolute)
                if len(links) >= max_links:
                    break

    html_tag = soup.find("html")
    language = str(html_tag.get("lang")) if isinstance(html_tag, Tag) and html_tag.get("lang") else None

    for element in soup(_REMOVED):
        element.decompose()
    text = " ".join(soup.get_text(" ", strip=True).split())[:max_text_chars]
    if not description:
        description = text[:200]

    return ExtractedPage(
        url=url, title=title[:300], description=description[:500], text=text,
        discovered_links=links, canonical_url=canonical, language=language,
        noindex=noindex, nofollow=nofollow,
    )
