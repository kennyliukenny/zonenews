import enum
import uuid
from datetime import datetime

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Table,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class CategoryEnum(str, enum.Enum):
    TRANSIT = "transit"
    FOOD = "food"
    SAFETY = "safety"
    HOUSING = "housing"
    POLITICS = "politics"
    CULTURE = "culture"
    OTHER = "other"


story_zones = Table(
    "story_zones",
    Base.metadata,
    Column("story_id", String, ForeignKey("stories.id"), primary_key=True),
    Column("zone_id", String, ForeignKey("zones.id"), primary_key=True),
)


class Zone(Base):
    __tablename__ = "zones"

    id: Mapped[str] = mapped_column(
        String, primary_key=True, default=lambda: str(uuid.uuid4())
    )
    name: Mapped[str] = mapped_column(String, nullable=False)
    slug: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    borough: Mapped[str] = mapped_column(String, nullable=False)
    center_lat: Mapped[float | None] = mapped_column(Float, nullable=True)
    center_lng: Mapped[float | None] = mapped_column(Float, nullable=True)
    story_count_today: Mapped[int] = mapped_column(Integer, default=0)

    stories: Mapped[list["Story"]] = relationship(
        secondary=story_zones, back_populates="zones"
    )

    def __repr__(self) -> str:
        return f"<Zone {self.slug}>"


class Story(Base):
    __tablename__ = "stories"

    id: Mapped[str] = mapped_column(
        String, primary_key=True, default=lambda: str(uuid.uuid4())
    )
    title: Mapped[str] = mapped_column(String, nullable=False)
    original_title: Mapped[str] = mapped_column(String, nullable=False)
    summary: Mapped[str | None] = mapped_column(String, nullable=True)
    extended_summary: Mapped[str | None] = mapped_column(String, nullable=True)
    source_name: Mapped[str] = mapped_column(String, nullable=False)
    source_url: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    source_tier: Mapped[int] = mapped_column(Integer, nullable=False)
    image_url: Mapped[str | None] = mapped_column(String, nullable=True)
    category: Mapped[str] = mapped_column(String, default=CategoryEnum.OTHER.value)
    is_breaking: Mapped[bool] = mapped_column(Boolean, default=False)
    quality_score: Mapped[float] = mapped_column(Float, default=0.0)
    published_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    ingested_at: Mapped[datetime] = mapped_column(DateTime, insert_default=datetime.utcnow)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    zones: Mapped[list[Zone]] = relationship(
        secondary=story_zones, back_populates="stories"
    )

    def __repr__(self) -> str:
        return f"<Story {self.title[:40]}>"
