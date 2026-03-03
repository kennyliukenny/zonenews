import logging

from zonenews.db.models import CategoryEnum
from zonenews.pipeline.fetcher import RawArticle

logger = logging.getLogger(__name__)

CATEGORY_KEYWORDS: dict[str, list[str]] = {
    CategoryEnum.TRANSIT.value: [
        "subway", "mta", "bus route", "bike lane", "traffic", "commute",
        "train", "l train", "ferry", "citibike", "citi bike", "metro-north",
        "lirr", "amtrak", "congestion pricing", "toll", "bridge closure",
        "tunnel", "pedestrian", "cyclist", "cycling", "transit",
        "bus", "station", "railroad", "rail",
    ],
    CategoryEnum.FOOD.value: [
        "restaurant", "bakery", "cafe", "coffee shop", "food", "dining",
        "bar", "opens", "closes", "closing", "opening", "brunch",
        "pizza", "ramen", "taco", "deli", "bodega", "grocery",
        "food hall", "michelin", "eatery", "bistro",
    ],
    CategoryEnum.SAFETY.value: [
        "crime", "shooting", "stabbing", "fire", "police", "arrest",
        "crash", "nypd", "fdny", "murder", "homicide", "robbery",
        "assault", "burglary", "theft", "investigation", "suspect",
        "victim", "emergency", "evacuation", "explosion",
    ],
    CategoryEnum.HOUSING.value: [
        "rent", "apartment", "housing", "eviction", "landlord",
        "affordable housing", "real estate", "condo", "co-op",
        "tenant", "lease", "zoning", "development", "rezoning",
        "construction", "building permit", "mortgage", "shelter",
        "homeless", "nycha",
    ],
    CategoryEnum.POLITICS.value: [
        "mayor", "city council", "council member", "election", "vote",
        "policy", "governor", "legislation", "bill", "budget",
        "democrat", "republican", "campaign", "primary", "ballot",
        "borough president", "public advocate", "comptroller",
        "albany", "city hall",
    ],
    CategoryEnum.CULTURE.value: [
        "museum", "concert", "festival", "art", "theater", "theatre",
        "gallery", "park", "event", "exhibit", "exhibition", "performance",
        "music", "film", "movie", "show", "library", "book",
        "mural", "street art", "comedy", "dance",
    ],
}


class Categorizer:
    def classify(self, article: RawArticle) -> str:
        # Layer 1: source-level hint
        if article.category_hint:
            return article.category_hint

        # Layer 2: keyword matching
        text = f"{article.title} {article.description}".lower()
        scores: dict[str, int] = {}

        for category, keywords in CATEGORY_KEYWORDS.items():
            count = sum(1 for kw in keywords if kw in text)
            if count > 0:
                scores[category] = count

        if not scores:
            return CategoryEnum.OTHER.value

        # Pick the category with the most keyword hits
        best = max(scores, key=scores.get)  # type: ignore[arg-type]
        logger.debug(
            "Categorized '%s' as %s (scores: %s)",
            article.title[:50],
            best,
            scores,
        )
        return best
