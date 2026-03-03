import json
import logging
from pathlib import Path

from sqlalchemy import select

from zonenews.db.engine import get_session
from zonenews.db.models import Zone

logger = logging.getLogger(__name__)

ZONES_FILE = Path(__file__).parent.parent / "data" / "zones.json"


async def seed_zones() -> int:
    zones_data = json.loads(ZONES_FILE.read_text())
    count = 0

    async with get_session() as session:
        for zone_def in zones_data:
            existing = await session.execute(
                select(Zone).where(Zone.slug == zone_def["slug"])
            )
            if existing.scalar_one_or_none() is not None:
                continue

            zone = Zone(
                name=zone_def["name"],
                slug=zone_def["slug"],
                borough=zone_def["borough"],
                center_lat=zone_def.get("center_lat"),
                center_lng=zone_def.get("center_lng"),
            )
            session.add(zone)
            count += 1

        await session.commit()

    logger.info("Seeded %d new zones (total defined: %d)", count, len(zones_data))
    return count
