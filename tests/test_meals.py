from datetime import datetime

import pytest
from django.urls import reverse
from django.utils import timezone

from checkin.models import CheckIn
from meals.models import MEAL_TYPE, Eaten, Meal
from tests.factories import HackerApplicationFactory


@pytest.mark.django_db
def test_repeated_meal_scan_shows_last_time_in_cet(organizer_client):
    client, _ = organizer_client
    application = HackerApplicationFactory()
    CheckIn(hacker=application, user=application.user, qr_identifier="qr-test").save()
    meal = Meal.objects.create(name="Dinner", kind=MEAL_TYPE[0][0], opened=True, times=1)
    eaten = Eaten.objects.create(meal=meal, user=application.user)
    Eaten.objects.filter(pk=eaten.pk).update(time=datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc))

    response = client.post(reverse("cool_meals_api"), {"meal_id": meal.id, "qr_id": "qr-test"})

    assert "Last one at 13:00:00" in response.json()["error"]
