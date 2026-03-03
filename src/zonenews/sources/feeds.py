from dataclasses import dataclass, field


@dataclass(frozen=True)
class FeedSource:
    name: str
    url: str
    tier: int
    default_zone_slugs: list[str] = field(default_factory=list)
    category_hint: str | None = None


TIER_1_FEEDS: list[FeedSource] = [
    FeedSource(
        name="Gothamist",
        url="https://gothamist.com/feed",
        tier=1,
    ),
    FeedSource(
        name="THE CITY",
        url="https://www.thecity.nyc/feed/",
        tier=1,
    ),
    FeedSource(
        name="Hell Gate",
        url="https://hellgatenyc.com/all-posts/rss",
        tier=1,
    ),
    FeedSource(
        name="Streetsblog NYC",
        url="https://nyc.streetsblog.org/feed/",
        tier=1,
        category_hint="transit",
    ),
    FeedSource(
        name="City Limits",
        url="https://citylimits.org/feed/",
        tier=1,
    ),
    FeedSource(
        name="Bklyner",
        url="https://bklyner.com/feed/",
        tier=1,
        default_zone_slugs=[
            "williamsburg-greenpoint",
            "dumbo-brooklyn-heights",
            "park-slope-gowanus",
            "bed-stuy",
            "crown-heights-prospect-heights",
            "bushwick",
            "sunset-park-bay-ridge",
            "flatbush-ditmas",
            "coney-island-brighton-beach",
        ],
    ),
    FeedSource(
        name="Brooklyn Paper",
        url="https://www.brooklynpaper.com/feed/",
        tier=1,
        default_zone_slugs=[
            "williamsburg-greenpoint",
            "dumbo-brooklyn-heights",
            "park-slope-gowanus",
            "bed-stuy",
            "crown-heights-prospect-heights",
            "bushwick",
            "sunset-park-bay-ridge",
            "flatbush-ditmas",
            "coney-island-brighton-beach",
        ],
    ),
    FeedSource(
        name="QNS",
        url="https://qns.com/feed/",
        tier=1,
        default_zone_slugs=[
            "astoria",
            "lic-sunnyside",
            "jackson-heights-elmhurst",
            "flushing",
            "forest-hills-rego-park",
            "jamaica",
            "rockaway",
        ],
    ),
    FeedSource(
        name="Bronx Times",
        url="https://www.bxtimes.com/feed/",
        tier=1,
        default_zone_slugs=[
            "south-bronx-mott-haven",
            "fordham-belmont",
            "riverdale-kingsbridge",
            "pelham-bay-throgs-neck",
            "co-op-city-baychester",
        ],
    ),
    FeedSource(
        name="amNewYork",
        url="https://www.amny.com/feed/",
        tier=1,
    ),
    FeedSource(
        name="West Side Rag",
        url="https://www.westsiderag.com/feed",
        tier=1,
        default_zone_slugs=["uws"],
    ),
    FeedSource(
        name="EV Grieve",
        url="https://evgrieve.com/feeds/posts/default?alt=rss",
        tier=1,
        default_zone_slugs=["east-village-noho"],
    ),
    FeedSource(
        name="Patch - Upper West Side",
        url="https://patch.com/new-york/upper-west-side-nyc/rss",
        tier=1,
        default_zone_slugs=["uws"],
    ),
    FeedSource(
        name="Patch - Upper East Side",
        url="https://patch.com/new-york/upper-east-side-nyc/rss",
        tier=1,
        default_zone_slugs=["ues"],
    ),
    FeedSource(
        name="Patch - Park Slope",
        url="https://patch.com/new-york/park-slope/rss",
        tier=1,
        default_zone_slugs=["park-slope-gowanus"],
    ),
]

ALL_FEEDS = TIER_1_FEEDS
