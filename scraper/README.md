# Global Intel Desk - Real-Time Intelligence Ingestion

This `/scraper` module provides a production-oriented ingestion system designed for near-real-time intelligence collection and event fusion.

## Architecture

- `collectors/`: Input connectors for RSS, sitemaps, section pages, and official alert feeds.
- `parsers/`: Article canonicalization and schema normalization.
- `enrichers/`: Deduplication, event clustering, corroboration, threat/credibility scoring, and geolocation extraction.
- `storage/`: Supabase persistence for normalized items, clusters, and alerts.
- `alerts/`: Rules engine to emit only high-impact corroborated incidents.
- `config/`: Environment-driven runtime configuration.

## Real-time ingestion model

- Polling interval defaults to every **30s** with jitter for source friendliness.
- Collectors are modular and can be expanded per region.
- Documents are parsed and normalized concurrently.
- Fuzzy deduplication uses normalized titles + `rapidfuzz`.
- Event clusters consolidate multi-source coverage into single incidents.
- Corroboration score increases with source diversity.
- Alerts are emitted only when threat + corroboration + source count thresholds are met.

## Environment variables

- `RSS_FEEDS`, `SITEMAPS`, `SECTIONS`, `OFFICIAL_ALERT_ENDPOINTS` (comma-separated URLs)
- `SUPABASE_URL`, `SUPABASE_KEY`
- Optional table names:
  - `SUPABASE_ITEMS_TABLE` (default: `intel_items`)
  - `SUPABASE_CLUSTERS_TABLE` (default: `intel_clusters`)
  - `SUPABASE_ALERTS_TABLE` (default: `intel_alerts`)

## Run

```bash
pip install -r scraper/requirements.txt
python -m scraper.main
```

## Supabase schema notes

Use JSONB for metadata and arrays for geolocations/article URLs. Suggested unique keys:

- `intel_items.canonical_url`
- `intel_clusters.cluster_id`
- `intel_alerts.cluster_id`
