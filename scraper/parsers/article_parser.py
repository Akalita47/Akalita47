from __future__ import annotations

from datetime import UTC, datetime
from urllib.parse import urlparse, urlunparse

import aiohttp
from bs4 import BeautifulSoup

from scraper.collectors.http import DEFAULT_HEADERS, fetch_text
from scraper.models import RawDocument


class ArticleParser:
    async def enrich_document(self, document: RawDocument, session: aiohttp.ClientSession) -> RawDocument:
        if document.title and document.body and document.summary:
            return document

        try:
            html = await fetch_text(session, document.url)
        except Exception:
            return document

        soup = BeautifulSoup(html, "html.parser")
        title = document.title or _meta_content(soup, "property", "og:title") or _meta_content(soup, "name", "title")
        summary = document.summary or _meta_content(soup, "name", "description") or _meta_content(soup, "property", "og:description")
        canonical = _canonical_url(soup, document.url)
        body = document.body or _extract_body_text(soup)
        published = document.published_at or _parse_published(soup)

        return RawDocument(
            source=document.source or (urlparse(canonical).hostname or "unknown"),
            url=canonical,
            title=title,
            summary=summary,
            body=body,
            published_at=published,
            metadata=document.metadata,
        )


async def create_parser_session() -> aiohttp.ClientSession:
    return aiohttp.ClientSession(headers=DEFAULT_HEADERS)


def _meta_content(soup: BeautifulSoup, attr: str, value: str) -> str | None:
    node = soup.find("meta", attrs={attr: value})
    if node:
        return node.get("content")
    return None


def _canonical_url(soup: BeautifulSoup, fallback_url: str) -> str:
    canonical = soup.find("link", attrs={"rel": "canonical"})
    url = canonical.get("href") if canonical else fallback_url
    parts = urlparse(url)
    return urlunparse((parts.scheme, parts.netloc, parts.path.rstrip("/"), "", "", ""))


def _extract_body_text(soup: BeautifulSoup) -> str:
    blocks = soup.select("article p, main p, p")
    texts = [block.get_text(" ", strip=True) for block in blocks]
    texts = [t for t in texts if len(t) > 30]
    return "\n".join(texts[:30])


def _parse_published(soup: BeautifulSoup) -> datetime | None:
    for selector, attr in (("meta[property='article:published_time']", "content"), ("time[datetime]", "datetime")):
        node = soup.select_one(selector)
        if node:
            value = node.get(attr)
            if value:
                try:
                    return datetime.fromisoformat(value.replace("Z", "+00:00"))
                except ValueError:
                    continue
    return datetime.now(UTC)
