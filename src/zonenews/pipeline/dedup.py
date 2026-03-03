import logging
import re
from datetime import datetime, timedelta
from difflib import SequenceMatcher

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from zonenews.db.models import Story
from zonenews.pipeline.fetcher import RawArticle

logger = logging.getLogger(__name__)


def _normalize_title(title: str) -> str:
    return re.sub(r"[^\w\s]", "", title.lower()).strip()


def _titles_are_similar(t1: str, t2: str, threshold: float) -> bool:
    n1 = _normalize_title(t1)
    n2 = _normalize_title(t2)
    return SequenceMatcher(None, n1, n2).ratio() >= threshold


async def _get_existing_urls(
    session: AsyncSession, urls: list[str]
) -> set[str]:
    if not urls:
        return set()
    result = await session.execute(
        select(Story.source_url).where(Story.source_url.in_(urls))
    )
    return {row[0] for row in result.all()}


async def _get_recent_titles(
    session: AsyncSession, hours: int = 24
) -> list[str]:
    cutoff = datetime.utcnow() - timedelta(hours=hours)
    result = await session.execute(
        select(Story.original_title).where(Story.ingested_at >= cutoff)
    )
    return [row[0] for row in result.all()]


async def deduplicate(
    articles: list[RawArticle],
    session: AsyncSession,
    threshold: float = 0.80,
) -> list[RawArticle]:
    if not articles:
        return []

    # Step 1: URL exact-match dedup against DB
    all_urls = [a.url for a in articles]
    existing_urls = await _get_existing_urls(session, all_urls)
    url_filtered = [a for a in articles if a.url not in existing_urls]
    url_deduped = len(articles) - len(url_filtered)
    if url_deduped:
        logger.info("URL dedup removed %d articles", url_deduped)

    # Step 2: Title similarity dedup (within batch + against recent DB titles)
    recent_titles = await _get_recent_titles(session)

    kept: list[RawArticle] = []
    for article in url_filtered:
        is_dup = False

        # Check against DB titles
        for existing_title in recent_titles:
            if _titles_are_similar(article.title, existing_title, threshold):
                is_dup = True
                break

        # Check against already-kept articles in this batch
        if not is_dup:
            for kept_article in kept:
                if _titles_are_similar(
                    article.title, kept_article.title, threshold
                ):
                    # Keep the one from the higher-tier source
                    if article.source_tier < kept_article.source_tier:
                        kept.remove(kept_article)
                        kept.append(article)
                    is_dup = True
                    break

        if not is_dup:
            kept.append(article)

    title_deduped = len(url_filtered) - len(kept)
    if title_deduped:
        logger.info("Title similarity dedup removed %d articles", title_deduped)

    logger.info(
        "Dedup: %d input → %d unique (-%d url, -%d title)",
        len(articles),
        len(kept),
        url_deduped,
        title_deduped,
    )
    return kept
