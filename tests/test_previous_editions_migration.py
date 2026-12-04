import importlib

import pytest
from django.apps import apps
from django.db.models import CharField
from django.db.models.functions import Cast

from applications.models import MentorApplication, VolunteerApplication
from tests.factories import MentorApplicationFactory, VolunteerApplicationFactory

migration = importlib.import_module(
    "applications.migrations.0065_previous_editions_2021_or_before"
)


@pytest.mark.parametrize(
    "keys, expected",
    [
        (["1"], "0"),
        (["0", "1"], "0"),
        (["1", "0"], "0"),
        (["1", "3"], "0,3"),
        (["0", "2", "5"], "0,2,5"),
    ],
)
def test_merge_2021_into_2021_or_before(keys, expected):
    assert migration.merge_2021_into_2021_or_before(keys) == expected


@pytest.mark.django_db
@pytest.mark.parametrize(
    "factory, model",
    [
        (MentorApplicationFactory, MentorApplication),
        (VolunteerApplicationFactory, VolunteerApplication),
    ],
)
def test_forwards_rewrites_stored_values(factory, model):
    stored = ["0,1", "1,3", "2,4", ""]
    pks = [factory().pk for _ in stored]
    for pk, value in zip(pks, stored):
        # Write the raw DB value: key 1 is no longer a valid choice.
        model.objects.filter(pk=pk).update(which_hack=value)

    migration.forwards(apps, None)

    raw = model.objects.filter(pk__in=pks).values_list(
        "pk", Cast("which_hack", CharField())
    )
    result = dict(raw)
    assert [result[pk] for pk in pks] == ["0", "0,3", "2,4", ""]
