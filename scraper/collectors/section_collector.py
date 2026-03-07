from __future__ import annotations

from collections.abc import AsyncIterator
from urllib.parse import urljoin, urlparse

import aiohttp
from bs4 import BeautifulSoup

from scraper.collectors.base import BaseCollector
from scraper.collectors.http import DEFAULT_HEADERS, fetch_text
from scraper.models import RawDocument


class SectionCollector(BaseCollector):
    name = "section"

    def __init__(self, section_urls: list[str]) -> None:
        self.section_urls = section_urls

    async def collect(self) -> AsyncIterator[RawDocument]:
        if not self.section_urls:
            return

        async with aiohttp.ClientSession(headers=DEFAULT_HEADERS) as session:
            for section_url in self.section_urls:
                try:
                    html = await fetch_text(session, section_url)
                except Exception:
                    continue

                soup = BeautifulSoup(html, "html.parser")
                links = soup.select("article a[href], a.headline[href], main a[href]")
                seen: set[str] = set()
                for link in links:
                    href = link.get("href")
                    if not href:
                        continue
                    url = urljoin(section_url, href)
                    if url in seen:
                        continue
                    seen.add(url)
                    source = urlparse(url).hostname or section_url
                    title = link.get_text(strip=True) or None
                    yield RawDocument(
                        source=source,
                        url=url,
                        title=title,
                        metadata={"collector": self.name, "section_url": section_url},
                    )
