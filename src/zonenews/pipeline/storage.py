import logging
from dataclasses import dataclass
from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from zonenews.db.models import Story, Zone
from zonenews.pipeline.fetcher import RawArticle
from zonenews.pipeline.summarizer import NewsBite

logger = logging.getLogger(__name__)


@dataclass
class ProcessedArticle:
    raw: RawArticle
    zone_slugs: list[str]
    news_bite: NewsBite
    category: str
    quality_score: float
    is_breaking: bool


async def _resolve_zones(
    session: AsyncSession, slugs: list[str]
) -> list[Zone]:
    if not slugs:
        return []
    result = await session.execute(
        select(Zone).where(Zone.slug.in_(slugs))
    )
    zones = list(result.scalars().all())
    if len(zones) != len(slugs):
        found = {z.slug for z in zones}
        missing = set(slugs) - found
        if missing:
            logger.warning("Zone slugs not found in DB: %s", missing)
    return zones


async def store_stories(
    session: AsyncSession,
    articles: list[ProcessedArticle],
) -> int:
    count = 0
    now = datetime.utcnow()

    for article in articles:
        zone_objs = await _resolve_zones(session, article.zone_slugs)

        story = Story(
            title=article.news_bite.headline,
            original_title=article.raw.title,
            summary=article.news_bite.summary,
            extended_summary=article.news_bite.why_it_matters,
            source_name=article.raw.source_name,
            source_url=article.raw.url,
            source_tier=article.raw.source_tier,
            image_url=article.raw.image_url,
            category=article.category,
            is_breaking=article.is_breaking,
            quality_score=article.quality_score,
            published_at=article.raw.published,
            ingested_at=now,
            expires_at=now + timedelta(hours=72),
            zones=zone_objs,
        )
        session.add(story)
        count += 1

        for zone in zone_objs:
            zone.story_count_today += 1

    await session.commit()
    logger.info("Stored %d stories", count)
    return count
