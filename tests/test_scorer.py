from datetime import datetime, timedelta

import pytest

from zonenews.pipeline.scorer import compute_quality_score, detect_breaking

from .conftest import make_article


def test_quality_score_tier1_recent_with_image():
    article = make_article(
        source_tier=1,
        published=datetime.utcnow() - timedelta(minutes=30),
        image_url="https://example.com/image.jpg",
    )
    score = compute_quality_score(article, zone_count=1)
    # tier1=0.4 + recent<1h=0.3 + 1zone=0.2 + image=0.1 = 1.0
    assert score == pytest.approx(1.0)


def test_quality_score_tier2_no_image():
    article = make_article(
        source_tier=2,
        published=datetime.utcnow() - timedelta(hours=4),
    )
    score = compute_quality_score(article, zone_count=2)
    # tier2=0.25 + 3-6h=0.1 + 2zones=0.15 + no_image=0 = 0.5
    assert score == 0.5


def test_quality_score_tier3_old():
    article = make_article(
        source_tier=3,
        published=datetime.utcnow() - timedelta(hours=12),
    )
    score = compute_quality_score(article, zone_count=5)
    # tier3=0.1 + >6h=0.0 + many_zones=0.1 + no_image=0 = 0.2
    assert score == 0.2


def test_detect_breaking_true():
    assert detect_breaking("BREAKING: Fire on 5th Avenue", "Crews responding")
    assert detect_breaking("Normal title", "This is an urgent emergency alert")


def test_detect_breaking_false():
    assert not detect_breaking("New bike lane opens", "The DOT announced plans")
