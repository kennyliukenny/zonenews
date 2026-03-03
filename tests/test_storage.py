import pytest
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from zonenews.db.models import Story
from zonenews.pipeline.storage import ProcessedArticle, store_stories
from zonenews.pipeline.summarizer import NewsBite

from .conftest import make_article


@pytest.mark.asyncio
async def test_store_stories(db_session):
    article = make_article(
        title="Test Story Title",
        url="https://example.com/store-test",
        description="A test story about Astoria.",
    )
    news_bite = NewsBite(
        headline="Test Headline",
        summary="A summary of the test story.",
    )
    processed = ProcessedArticle(
        raw=article,
        zone_slugs=["astoria"],
        news_bite=news_bite,
        category="other",
        quality_score=0.7,
        is_breaking=False,
    )

    count = await store_stories(db_session, [processed])
    assert count == 1

    # Verify in DB (eagerly load zones to avoid MissingGreenlet)
    result = await db_session.execute(
        select(Story)
        .options(selectinload(Story.zones))
        .where(Story.source_url == "https://example.com/store-test")
    )
    story = result.scalar_one()
    assert story.title == "Test Headline"
    assert story.summary == "A summary of the test story."
    assert story.category == "other"
    assert story.quality_score == 0.7
    assert story.expires_at is not None

    # Verify zone relationship
    assert len(story.zones) == 1
    assert story.zones[0].slug == "astoria"


@pytest.mark.asyncio
async def test_store_stories_multi_zone(db_session):
    article = make_article(
        title="Multi-zone Story",
        url="https://example.com/multi-zone-test",
    )
    news_bite = NewsBite(headline="Multi Zone", summary="Spans zones.")
    processed = ProcessedArticle(
        raw=article,
        zone_slugs=["astoria", "midtown"],
        news_bite=news_bite,
        category="transit",
        quality_score=0.5,
        is_breaking=False,
    )

    count = await store_stories(db_session, [processed])
    assert count == 1

    result = await db_session.execute(
        select(Story)
        .options(selectinload(Story.zones))
        .where(Story.source_url == "https://example.com/multi-zone-test")
    )
    story = result.scalar_one()
    assert len(story.zones) == 2
    zone_slugs = {z.slug for z in story.zones}
    assert zone_slugs == {"astoria", "midtown"}


@pytest.mark.asyncio
async def test_store_stories_unknown_zone_warning(db_session):
    article = make_article(
        title="Unknown Zone Story",
        url="https://example.com/unknown-zone",
    )
    news_bite = NewsBite(headline="Unknown", summary="Goes nowhere.")
    processed = ProcessedArticle(
        raw=article,
        zone_slugs=["nonexistent-zone"],
        news_bite=news_bite,
        category="other",
        quality_score=0.3,
        is_breaking=False,
    )

    count = await store_stories(db_session, [processed])
    assert count == 1

    result = await db_session.execute(
        select(Story)
        .options(selectinload(Story.zones))
        .where(Story.source_url == "https://example.com/unknown-zone")
    )
    story = result.scalar_one()
    assert len(story.zones) == 0
