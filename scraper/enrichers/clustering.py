from __future__ import annotations

import hashlib
from collections import defaultdict
from datetime import UTC, datetime

from rapidfuzz import fuzz

from scraper.enrichers.text_utils import normalize_title
from scraper.models import EventCluster, NormalizedItem


class EventClusterer:
    def __init__(self, threshold: int = 84) -> None:
        self.threshold = threshold

    def cluster(self, items: list[NormalizedItem]) -> tuple[list[NormalizedItem], list[EventCluster]]:
        groups: dict[str, list[NormalizedItem]] = defaultdict(list)

        for item in items:
            target_cluster = None
            normalized = normalize_title(item.title)
            for cluster_key, cluster_items in groups.items():
                anchor = normalize_title(cluster_items[0].title)
                if fuzz.token_set_ratio(normalized, anchor) >= self.threshold:
                    target_cluster = cluster_key
                    break
            if target_cluster is None:
                target_cluster = hashlib.sha1(normalized.encode()).hexdigest()[:16]
            item.cluster_id = target_cluster
            groups[target_cluster].append(item)

        clusters: list[EventCluster] = []
        now = datetime.now(UTC)
        for cluster_id, cluster_items in groups.items():
            sources = sorted({item.source for item in cluster_items})
            clusters.append(
                EventCluster(
                    cluster_id=cluster_id,
                    representative_title=cluster_items[0].title,
                    category=cluster_items[0].category,
                    first_seen_at=min((item.published_at or now) for item in cluster_items),
                    last_seen_at=max((item.published_at or now) for item in cluster_items),
                    threat_score=max(item.threat_score for item in cluster_items),
                    credibility_score=sum(item.credibility_score for item in cluster_items) / len(cluster_items),
                    corroboration_score=max(item.corroboration_score for item in cluster_items),
                    source_count=len(sources),
                    article_count=len(cluster_items),
                    geolocations=sorted({geo for item in cluster_items for geo in item.geolocations}),
                    article_urls=[item.canonical_url for item in cluster_items],
                )
            )

        return items, clusters
