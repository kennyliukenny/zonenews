import pytest

from zonenews.config import Settings
from zonenews.pipeline.geotagger import GeoTagger

from .conftest import make_article


@pytest.fixture
def geotagger():
    settings = Settings(claude_api_key="", spacy_model="en_core_web_sm")
    return GeoTagger(settings)


@pytest.mark.asyncio
async def test_source_level_tagging(geotagger):
    article = make_article(
        title="Local bakery opens",
        description="A new bakery opened today.",
        default_zone_slugs=["astoria"],
    )
    zones = await geotagger.tag(article)
    assert "astoria" in zones


@pytest.mark.asyncio
async def test_gazetteer_lookup_neighborhood(geotagger):
    article = make_article(
        title="New protected bike lane coming to Bed-Stuy",
        description="The DOT announced plans for a protected bike lane in Bedford-Stuyvesant.",
    )
    zones = await geotagger.tag(article)
    assert "bed-stuy" in zones


@pytest.mark.asyncio
async def test_gazetteer_lookup_landmark(geotagger):
    article = make_article(
        title="Rockefeller Center hosts holiday event",
        description="The annual holiday tree lighting at Rockefeller Center draws crowds.",
    )
    zones = await geotagger.tag(article)
    assert "midtown" in zones


@pytest.mark.asyncio
async def test_fallback_to_citywide(geotagger):
    article = make_article(
        title="Stock market rises on Tuesday",
        description="The stock market showed gains across all sectors.",
    )
    zones = await geotagger.tag(article)
    assert "citywide" in zones


@pytest.mark.asyncio
async def test_multi_zone_assignment(geotagger):
    article = make_article(
        title="Williamsburg Bridge repairs affect traffic in both Williamsburg and Lower East Side",
        description="Construction on the Williamsburg Bridge is causing delays.",
    )
    zones = await geotagger.tag(article)
    assert "williamsburg-greenpoint" in zones or "chinatown-les" in zones
