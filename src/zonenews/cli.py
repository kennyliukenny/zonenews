import asyncio
import functools

import click

from zonenews.config import get_settings
from zonenews.logging_config import setup_logging


def async_command(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        return asyncio.run(func(*args, **kwargs))

    return wrapper


@click.group()
def cli():
    """ZoneNews content pipeline CLI."""
    pass


@cli.command()
@async_command
async def init():
    """Initialize the database and seed zones."""
    from zonenews.db.engine import init_db
    from zonenews.db.seed import seed_zones

    settings = get_settings()
    setup_logging(settings.log_level)

    await init_db()
    count = await seed_zones()
    click.echo(f"Database initialized. {count} zones seeded.")


@cli.command(name="seed-zones")
@async_command
async def seed_zones_cmd():
    """Re-seed the zone table from zones.json."""
    from zonenews.db.engine import init_db
    from zonenews.db.seed import seed_zones

    settings = get_settings()
    setup_logging(settings.log_level)

    await init_db()
    count = await seed_zones()
    click.echo(f"{count} new zones seeded.")


@cli.command()
@async_command
async def run():
    """Run the pipeline once."""
    from zonenews.db.engine import init_db
    from zonenews.db.seed import seed_zones
    from zonenews.pipeline.runner import PipelineRunner

    settings = get_settings()
    setup_logging(settings.log_level)

    await init_db()
    await seed_zones()

    runner = PipelineRunner(settings)
    result = await runner.run_once()

    click.echo(f"Fetched:     {result.articles_fetched}")
    click.echo(f"After dedup: {result.articles_after_dedup}")
    click.echo(f"Stored:      {result.articles_stored}")
    click.echo(f"Duration:    {result.duration_seconds:.1f}s")
    if result.errors:
        click.echo(f"Errors:      {len(result.errors)}")


@cli.command()
@click.option("--interval", default=None, type=int, help="Minutes between runs")
@async_command
async def watch(interval: int | None):
    """Run the pipeline on a loop."""
    import logging

    from zonenews.db.engine import init_db
    from zonenews.db.seed import seed_zones
    from zonenews.pipeline.runner import PipelineRunner

    settings = get_settings()
    if interval is not None:
        settings.fetch_interval_minutes = interval
    setup_logging(settings.log_level)
    logger = logging.getLogger(__name__)

    await init_db()
    await seed_zones()

    runner = PipelineRunner(settings)
    click.echo(
        f"Starting watch mode (every {settings.fetch_interval_minutes} min). Ctrl+C to stop."
    )

    while True:
        try:
            result = await runner.run_once()
            logger.info(
                "Cycle complete: %d stored. Sleeping %d min.",
                result.articles_stored,
                settings.fetch_interval_minutes,
            )
        except Exception:
            logger.exception("Pipeline cycle failed")
        await asyncio.sleep(settings.fetch_interval_minutes * 60)
