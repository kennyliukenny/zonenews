import logging
from datetime import datetime

from zonenews.pipeline.fetcher import RawArticle

logger = logging.getLogger(__name__)

BREAKING_KEYWORDS = [
    "breaking",
    "urgent",
    "just in",
    "developing",
    "alert",
    "emergency",
    "shooting",
    "explosion",
    "crash",
    "fire",
    "evacuation",
    "suspended",
    "shutdown",
    "derailment",
    "collapsed",
    "major delays",
]


def compute_quality_score(article: RawArticle, zone_count: int) -> float:
    score = 0.0

    # Source tier component (max 0.4)
    tier_scores = {1: 0.4, 2: 0.25, 3: 0.1}
    score += tier_scores.get(article.source_tier, 0.1)

    # Recency component (max 0.3)
    if article.published:
        age_hours = (datetime.utcnow() - article.published).total_seconds() / 3600
        if age_hours < 1:
            score += 0.3
        elif age_hours < 3:
            score += 0.2
        elif age_hours < 6:
            score += 0.1

    # Geo-specificity component (max 0.2)
    if zone_count == 1:
        score += 0.2
    elif 1 < zone_count <= 3:
        score += 0.15
    else:
        score += 0.1

    # Image bonus (max 0.1)
    if article.image_url:
        score += 0.1

    return min(score, 1.0)


def detect_breaking(title: str, description: str) -> bool:
    text = f"{title} {description}".lower()
    return any(kw in text for kw in BREAKING_KEYWORDS)
