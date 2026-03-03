from zonenews.pipeline.categorizer import Categorizer

from .conftest import make_article


def test_category_hint_overrides():
    cat = Categorizer()
    article = make_article(
        title="Something unrelated",
        description="Not about transit at all.",
        category_hint="transit",
    )
    assert cat.classify(article) == "transit"


def test_transit_keywords():
    cat = Categorizer()
    article = make_article(
        title="MTA announces subway service changes",
        description="The L train will be suspended this weekend for maintenance.",
    )
    assert cat.classify(article) == "transit"


def test_food_keywords():
    cat = Categorizer()
    article = make_article(
        title="Beloved bakery closing after 40 years",
        description="The popular restaurant on Ditmars Boulevard will close next month.",
    )
    assert cat.classify(article) == "food"


def test_safety_keywords():
    cat = Categorizer()
    article = make_article(
        title="NYPD investigating shooting in the Bronx",
        description="Police responded to reports of a shooting early this morning.",
    )
    assert cat.classify(article) == "safety"


def test_housing_keywords():
    cat = Categorizer()
    article = make_article(
        title="New affordable housing development approved",
        description="The city council voted to approve a new rent-stabilized apartment building.",
    )
    assert cat.classify(article) == "housing"


def test_politics_keywords():
    cat = Categorizer()
    article = make_article(
        title="Mayor announces new budget proposal",
        description="The city council will vote on the proposed budget next week.",
    )
    assert cat.classify(article) == "politics"


def test_culture_keywords():
    cat = Categorizer()
    article = make_article(
        title="New art exhibition opens at the Brooklyn Museum",
        description="The gallery features works from local artists.",
    )
    assert cat.classify(article) == "culture"


def test_other_when_no_keywords():
    cat = Categorizer()
    article = make_article(
        title="Something entirely generic happened",
        description="Details are sparse about this topic.",
    )
    assert cat.classify(article) == "other"
