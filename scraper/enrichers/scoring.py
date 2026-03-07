from __future__ import annotations

from collections import Counter

from scraper.models import NormalizedItem

THREAT_KEYWORDS = {
    "conflict": ["missile", "strike", "war", "attack", "troops", "militia"],
    "cyber": ["ransomware", "breach", "ddos", "malware", "exploit"],
    "disaster": ["earthquake", "flood", "wildfire", "evacuation", "hurricane"],
    "health": ["outbreak", "virus", "pandemic", "cholera", "ebola"],
}

SOURCE_CREDIBILITY = {
    "reuters": 0.90,
    "ap": 0.88,
    "bbc": 0.85,
    "aljazeera": 0.80,
    "default": 0.65,
}

GEO_TERMS = [
    "ukraine", "russia", "gaza", "israel", "taiwan", "china", "sudan", "sahel", "myanmar",
    "syria", "iran", "iraq", "pakistan", "india", "afghanistan", "yemen", "somalia",
]


def classify_category(text: str) -> str:
    lowered = text.lower()
    scores = {cat: sum(1 for kw in kws if kw in lowered) for cat, kws in THREAT_KEYWORDS.items()}
    category, score = max(scores.items(), key=lambda x: x[1])
    return category if score else "general"


def threat_score(text: str, category: str) -> float:
    if category == "general":
        return 0.15
    keywords = THREAT_KEYWORDS[category]
    hits = sum(1 for kw in keywords if kw in text.lower())
    return min(1.0, 0.25 + hits * 0.15)


def credibility_score(source: str, text: str) -> float:
    base = SOURCE_CREDIBILITY["default"]
    source_lower = source.lower()
    for known, value in SOURCE_CREDIBILITY.items():
        if known in source_lower:
            base = value
            break

    if len(text) > 2500:
        base += 0.05
    if "official" in source_lower or "gov" in source_lower:
        base += 0.07
    return min(1.0, base)


def extract_geolocations(text: str) -> list[str]:
    lowered = text.lower()
    found = [term.title() for term in GEO_TERMS if term in lowered]
    return sorted(set(found))


def corroboration_score(items: list[NormalizedItem]) -> float:
    if not items:
        return 0.0
    source_counts = Counter(item.source.lower() for item in items)
    unique_sources = len(source_counts)
    intensity = min(1.0, unique_sources / 5)
    return round(0.3 + intensity * 0.7, 3)
