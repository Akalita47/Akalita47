from __future__ import annotations

import asyncio
import logging
import random
from collections import defaultdict

from scraper.alerts.rules import build_alerts
from scraper.collectors.official_alerts_collector import OfficialAlertsCollector
from scraper.collectors.rss_collector import RSSCollector
from scraper.collectors.section_collector import SectionCollector
from scraper.collectors.sitemap_collector import SitemapCollector
from scraper.config.settings import IntelligenceConfig, PollingConfig, SupabaseConfig, load_collector_config
from scraper.enrichers.clustering import EventClusterer
from scraper.enrichers.deduplicator import Deduplicator
from scraper.enrichers.scoring import corroboration_score
from scraper.models import NormalizedItem, RawDocument
from scraper.parsers.article_parser import ArticleParser, create_parser_session
from scraper.parsers.normalizer import normalize_document
from scraper.storage.supabase_store import SupabaseStore

logger = logging.getLogger(__name__)


class IngestionEngine:
    def __init__(self) -> None:
        collector_cfg = load_collector_config()
        self.polling = PollingConfig()
        self.intel_cfg = IntelligenceConfig()
        self.collectors = [
            RSSCollector(collector_cfg.rss_feeds),
            SitemapCollector(collector_cfg.sitemaps),
            SectionCollector(collector_cfg.sections),
            OfficialAlertsCollector(collector_cfg.official_alert_endpoints),
        ]
        self.parser = ArticleParser()
        self.deduplicator = Deduplicator(self.intel_cfg.dedup_threshold)
        self.clusterer = EventClusterer(self.intel_cfg.cluster_threshold)
        self.store = SupabaseStore(SupabaseConfig())

    async def run_forever(self) -> None:
        logger.info("Starting Global Intel Desk real-time ingestion loop")
        while True:
            try:
                await self.run_once()
            except Exception:
                logger.exception("Ingestion cycle failed")
            delay = self.polling.interval_seconds + random.randint(0, self.polling.jitter_seconds)
            await asyncio.sleep(delay)

    async def run_once(self) -> None:
        raw_docs = await self._collect_documents()
        if not raw_docs:
            logger.info("No documents collected in this cycle")
            return

        parsed_docs = await self._parse_documents(raw_docs)
        normalized_items = [item for doc in parsed_docs if (item := normalize_document(doc))]
        unique_items = [item for item in normalized_items if not self.deduplicator.is_duplicate(item)]
        if not unique_items:
            logger.info("All collected documents were deduplicated")
            return

        self._apply_corroboration(unique_items)
        enriched_items, clusters = self.clusterer.cluster(unique_items)
        alerts = build_alerts(clusters, self.intel_cfg)

        self.store.save_items(enriched_items)
        self.store.save_clusters(clusters)
        self.store.save_alerts(alerts)

        logger.info(
            "Cycle complete: docs=%s unique=%s clusters=%s alerts=%s",
            len(raw_docs),
            len(unique_items),
            len(clusters),
            len(alerts),
        )

    async def _collect_documents(self) -> list[RawDocument]:
        docs: list[RawDocument] = []
        for collector in self.collectors:
            async for document in collector.collect():
                docs.append(document)
                if len(docs) >= self.polling.batch_size:
                    return docs
        return docs

    async def _parse_documents(self, docs: list[RawDocument]) -> list[RawDocument]:
        async with await create_parser_session() as session:
            tasks = [self.parser.enrich_document(doc, session) for doc in docs]
            return await asyncio.gather(*tasks, return_exceptions=False)

    def _apply_corroboration(self, items: list[NormalizedItem]) -> None:
        by_category_geo: dict[str, list[NormalizedItem]] = defaultdict(list)
        for item in items:
            geo_key = ",".join(item.geolocations) if item.geolocations else "global"
            by_category_geo[f"{item.category}:{geo_key}"].append(item)

        for group_items in by_category_geo.values():
            score = corroboration_score(group_items)
            for item in group_items:
                item.corroboration_score = score
