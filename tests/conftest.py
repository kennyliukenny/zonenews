import asyncio
from collections.abc import AsyncGenerator
from datetime import datetime, timedelta

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from zonenews.db.models import Base, Zone
from zonenews.pipeline.fetcher import RawArticle


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    engine = create_async_engine("sqlite+aiosqlite://", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    async with session_factory() as session:
        # Seed a few test zones
        zones = [
            Zone(name="Astoria", slug="astoria", borough="Queens"),
            Zone(name="Midtown", slug="midtown", borough="Manhattan"),
            Zone(name="Bed-Stuy", slug="bed-stuy", borough="Brooklyn"),
            Zone(name="Citywide", slug="citywide", borough="NYC"),
            Zone(
                name="Upper West Side", slug="uws", borough="Manhattan"
            ),
            Zone(
                name="East Village/NoHo",
                slug="east-village-noho",
                borough="Manhattan",
            ),
        ]
        session.add_all(zones)
        await session.commit()
        yield session

    await engine.dispose()


def make_article(
    title: str = "Test Article",
    url: str = "https://example.com/test",
    description: str = "A test article about NYC",
    source_name: str = "Test Source",
    source_tier: int = 1,
    published: datetime | None = None,
    default_zone_slugs: list[str] | None = None,
    category_hint: str | None = None,
    image_url: str | None = None,
) -> RawArticle:
    return RawArticle(
        title=title,
        url=url,
        published=published or datetime.utcnow(),
        description=description,
        image_url=image_url,
        source_name=source_name,
        source_tier=source_tier,
        default_zone_slugs=default_zone_slugs or [],
        category_hint=category_hint,
    )
