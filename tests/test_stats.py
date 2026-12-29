import json

import pytest

from applications.models import APP_CONFIRMED
from applications.models.hacker import HackerApplication
from applications.models.mentor import MentorApplication
from stats.views import get_stats
from tests.factories import HackerApplicationFactory, MentorApplicationFactory


@pytest.mark.django_db
def test_tshirt_stats_sorted_by_size():
    for size in ["L", "XS", "XXL", "M"]:
        HackerApplicationFactory(tshirt_size=size)

    data = json.loads(get_stats(HackerApplication).content)

    assert [row["tshirt"] for row in data["tshirt"]] == [
        "Unisex - XS", "Unisex - M", "Unisex - L", "Unisex - XXL",
    ]


@pytest.mark.django_db
def test_mentor_occupation_stats():
    MentorApplicationFactory(occupation="WORKING")
    MentorApplicationFactory(occupation="STUDYING", status=APP_CONFIRMED)
    MentorApplicationFactory(occupation="BOTH", status=APP_CONFIRMED)

    data = json.loads(get_stats(MentorApplication).content)

    assert data["occupation"] == {"Working": 1, "Studying": 1, "Both": 1}
    assert data["occupation_confirmed"] == {"Studying": 1, "Both": 1}
