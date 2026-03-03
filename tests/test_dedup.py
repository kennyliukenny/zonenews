import pytest

from zonenews.pipeline.dedup import (
    _normalize_title,
    _titles_are_similar,
    deduplicate,
)

from .conftest import make_article


def test_normalize_title():
    assert _normalize_title("  Hello, World!  ") == "hello world"
    assert _normalize_title("NYC's Best Pizza") == "nycs best pizza"


def test_titles_are_similar_exact():
    assert _titles_are_similar("Fire on Main Street", "Fire on Main Street", 0.8)


def test_titles_are_similar_close():
    assert _titles_are_similar(
        "Fire breaks out on Main Street in Brooklyn",
        "Fire breaks out on Main St in Brooklyn",
        0.8,
    )


def test_titles_are_not_similar():
    assert not _titles_are_similar(
        "Fire breaks out on Main Street",
        "New bike lane opens in Queens",
        0.8,
    )


@pytest.mark.asyncio
async def test_url_dedup(db_session):
    from zonenews.db.models import Story

    # Insert a story directly into the DB
    story = Story(
        title="Existing Story",
        original_title="Existing Story",
        source_name="Test",
        source_url="https://example.com/existing",
        source_tier=1,
    )
    db_session.add(story)
    await db_session.commit()

    articles = [
        make_article(url="https://example.com/existing", title="Existing Story"),
        make_article(url="https://example.com/new", title="Brand New Story"),
    ]

    result = await deduplicate(articles, db_session, threshold=0.8)
    assert len(result) == 1
    assert result[0].url == "https://example.com/new"


@pytest.mark.asyncio
async def test_title_similarity_dedup_within_batch(db_session):
    articles = [
        make_article(
            url="https://a.com/1",
            title="Major fire breaks out in Bed-Stuy apartment",
            source_tier=1,
        ),
        make_article(
            url="https://b.com/1",
            title="Major fire breaks out in Bed-Stuy apartment building",
            source_tier=2,
        ),
        make_article(
            url="https://c.com/1",
            title="New bike lane opens in Astoria",
        ),
    ]

    result = await deduplicate(articles, db_session, threshold=0.8)
    urls = {a.url for a in result}
    # The two similar fire articles should be deduped to one (tier 1 kept)
    assert "https://a.com/1" in urls
    assert "https://b.com/1" not in urls
    # The bike lane article should remain
    assert "https://c.com/1" in urls
    assert len(result) == 2
