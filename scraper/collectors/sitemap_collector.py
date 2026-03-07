from __future__ import annotations

from collections.abc import AsyncIterator
from datetime import datetime
from urllib.parse import urlparse

import aiohttp
from bs4 import BeautifulSoup

from scraper.collectors.base import BaseCollector
from scraper.collectors.http import DEFAULT_HEADERS, fetch_text
from scraper.models import RawDocument


class SitemapCollector(BaseCollector):
    name = "sitemap"

    def __init__(self, sitemaps: list[str]) -> None:
        self.sitemaps = sitemaps

    async def collect(self) -> AsyncIterator[RawDocument]:
        if not self.sitemaps:
            return

        async with aiohttp.ClientSession(headers=DEFAULT_HEADERS) as session:
            for sitemap_url in self.sitemaps:
                try:
                    xml = await fetch_text(session, sitemap_url)
                except Exception:
                    continue

                soup = BeautifulSoup(xml, "xml")
                for url_node in soup.find_all("url"):
                    loc = url_node.find("loc")
                    if not loc or not loc.text:
                        continue
                    lastmod = url_node.find("lastmod")
                    published = _parse_iso(lastmod.text if lastmod else None)
                    host = urlparse(loc.text).hostname or sitemap_url
                    yield RawDocument(
                        source=host,
                        url=loc.text,
                        published_at=published,
                        metadata={"collector": self.name, "sitemap_url": sitemap_url},
                    )


def _parse_iso(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
