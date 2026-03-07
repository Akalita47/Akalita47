from __future__ import annotations

from rapidfuzz import fuzz

from scraper.enrichers.text_utils import normalize_title
from scraper.models import NormalizedItem


class Deduplicator:
    def __init__(self, threshold: int = 92) -> None:
        self.threshold = threshold
        self._seen_titles: list[str] = []

    def is_duplicate(self, item: NormalizedItem) -> bool:
        if not item.title:
            return False
        normalized = normalize_title(item.title)
        for prior in self._seen_titles[-5000:]:
            if fuzz.ratio(normalized, prior) >= self.threshold:
                return True
        self._seen_titles.append(normalized)
        return False
