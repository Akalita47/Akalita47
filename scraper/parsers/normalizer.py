from __future__ import annotations

from datetime import UTC, datetime

from scraper.enrichers.scoring import classify_category, credibility_score, extract_geolocations, threat_score
from scraper.models import NormalizedItem, RawDocument


def normalize_document(doc: RawDocument) -> NormalizedItem | None:
    if not doc.url or not doc.title:
        return None

    body = doc.body or ""
    summary = doc.summary or body[:280]
    text = f"{doc.title}\n{summary}\n{body}"
    category = classify_category(text)

    return NormalizedItem(
        source=doc.source,
        canonical_url=doc.url,
        title=doc.title.strip(),
        summary=summary.strip(),
        body=body.strip(),
        published_at=doc.published_at,
        ingested_at=datetime.now(UTC),
        category=category,
        threat_score=threat_score(text, category),
        credibility_score=credibility_score(doc.source, text),
        corroboration_score=0.0,
        geolocations=extract_geolocations(text),
        metadata=doc.metadata,
    )
