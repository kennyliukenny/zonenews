import asyncio
import logging
import re
from dataclasses import dataclass, field
from datetime import datetime
from email.utils import parsedate_to_datetime

import feedparser
import httpx

from zonenews.sources.feeds import FeedSource

logger = logging.getLogger(__name__)


@dataclass
class RawArticle:
    title: str
    url: str
    published: datetime | None
    description: str
    image_url: str | None
    source_name: str
    source_tier: int
    default_zone_slugs: list[str] = field(default_factory=list)
    category_hint: str | None = None


def _strip_html(text: str) -> str:
    return re.sub(r"<[^>]+>", "", text).strip()


def _parse_published(entry: dict) -> datetime | None:
    if hasattr(entry, "published_parsed") and entry.published_parsed:
        try:
            from time import mktime

            return datetime.utcfromtimestamp(mktime(entry.published_parsed))
        except (ValueError, OverflowError):
            pass
    if hasattr(entry, "published") and entry.published:
        try:
            return parsedate_to_datetime(entry.published)
        except (ValueError, TypeError):
            pass
    return None


def _extract_image(entry: dict) -> str | None:
    # Check media:content
    media = entry.get("media_content", [])
    if media:
        for m in media:
            url = m.get("url", "")
            if url:
                return url

    # Check media:thumbnail
    thumb = entry.get("media_thumbnail", [])
    if thumb:
        for t in thumb:
            url = t.get("url", "")
            if url:
                return url

    # Check enclosures
    enclosures = entry.get("enclosures", [])
    for enc in enclosures:
        if enc.get("type", "").startswith("image/"):
            return enc.get("href") or enc.get("url")

    return None


async def _fetch_single_feed(
    client: httpx.AsyncClient, feed: FeedSource
) -> list[RawArticle]:
    try:
        response = await client.get(feed.url, follow_redirects=True)
        response.raise_for_status()
    except httpx.HTTPError as e:
        logger.warning("Failed to fetch %s: %s", feed.name, e)
        return []

    parsed = feedparser.parse(response.content)

    if parsed.bozo and not parsed.entries:
        logger.warning(
            "Feed %s had parse errors and no entries: %s",
            feed.name,
            parsed.bozo_exception,
        )
        return []

    articles = []
    for entry in parsed.entries:
        title = entry.get("title", "").strip()
        link = entry.get("link", "").strip()
        if not title or not link:
            continue

        description = _strip_html(
            entry.get("summary", "") or entry.get("description", "")
        )

        articles.append(
            RawArticle(
                title=title,
                url=link,
                published=_parse_published(entry),
                description=description,
                image_url=_extract_image(entry),
                source_name=feed.name,
                source_tier=feed.tier,
                default_zone_slugs=list(feed.default_zone_slugs),
                category_hint=feed.category_hint,
            )
        )

    logger.info("Fetched %d articles from %s", len(articles), feed.name)
    return articles


async def fetch_all_feeds(feeds: list[FeedSource]) -> list[RawArticle]:
    async with httpx.AsyncClient(
        timeout=30.0,
        headers={"User-Agent": "ZoneNews/0.1 (news aggregator)"},
    ) as client:
        tasks = [_fetch_single_feed(client, feed) for feed in feeds]
        results = await asyncio.gather(*tasks, return_exceptions=True)

    articles = []
    for i, result in enumerate(results):
        if isinstance(result, Exception):
            logger.warning("Feed %s raised: %s", feeds[i].name, result)
            continue
        articles.extend(result)

    logger.info("Total raw articles fetched: %d", len(articles))
    return articles
