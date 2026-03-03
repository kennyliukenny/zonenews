import logging
import time
from dataclasses import dataclass, field

from zonenews.config import Settings
from zonenews.db.engine import get_session
from zonenews.pipeline.categorizer import Categorizer
from zonenews.pipeline.dedup import deduplicate
from zonenews.pipeline.fetcher import fetch_all_feeds
from zonenews.pipeline.geotagger import GeoTagger
from zonenews.pipeline.scorer import compute_quality_score, detect_breaking
from zonenews.pipeline.storage import ProcessedArticle, store_stories
from zonenews.pipeline.summarizer import Summarizer
from zonenews.sources.feeds import ALL_FEEDS

logger = logging.getLogger(__name__)


@dataclass
class PipelineResult:
    articles_fetched: int = 0
    articles_after_dedup: int = 0
    articles_stored: int = 0
    duration_seconds: float = 0.0
    errors: list[str] = field(default_factory=list)


class PipelineRunner:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.geotagger = GeoTagger(settings)
        self.summarizer = Summarizer(settings)
        self.categorizer = Categorizer()

    async def run_once(self) -> PipelineResult:
        start = time.monotonic()
        result = PipelineResult()

        # 1. Fetch
        logger.info("Fetching RSS feeds...")
        raw_articles = await fetch_all_feeds(ALL_FEEDS)
        result.articles_fetched = len(raw_articles)
        logger.info("Fetched %d raw articles", len(raw_articles))

        if not raw_articles:
            result.duration_seconds = time.monotonic() - start
            return result

        # 2. Deduplicate
        async with get_session() as session:
            unique_articles = await deduplicate(
                raw_articles,
                session,
                self.settings.dedup_similarity_threshold,
            )
        result.articles_after_dedup = len(unique_articles)
        logger.info("After dedup: %d articles", len(unique_articles))

        if not unique_articles:
            result.duration_seconds = time.monotonic() - start
            return result

        # 3-6. Process each article
        processed: list[ProcessedArticle] = []
        for article in unique_articles:
            try:
                zone_slugs = await self.geotagger.tag(article)
                news_bite = await self.summarizer.summarize(article)
                category = self.categorizer.classify(article)
                quality = compute_quality_score(article, len(zone_slugs))
                is_breaking = detect_breaking(
                    article.title, article.description
                )

                processed.append(
                    ProcessedArticle(
                        raw=article,
                        zone_slugs=zone_slugs,
                        news_bite=news_bite,
                        category=category,
                        quality_score=quality,
                        is_breaking=is_breaking,
                    )
                )
            except Exception as e:
                logger.error(
                    "Failed to process article '%s': %s",
                    article.url,
                    e,
                    exc_info=True,
                )
                result.errors.append(f"{article.url}: {e}")

        # 7. Store
        if processed:
            async with get_session() as session:
                result.articles_stored = await store_stories(
                    session, processed
                )

        result.duration_seconds = time.monotonic() - start
        logger.info(
            "Pipeline complete: %d fetched, %d after dedup, %d stored in %.1fs",
            result.articles_fetched,
            result.articles_after_dedup,
            result.articles_stored,
            result.duration_seconds,
        )
        return result
