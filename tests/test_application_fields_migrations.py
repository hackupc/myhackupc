import pytest
from django.contrib.auth import get_user_model
from django.db import connection
from django.db.migrations.executor import MigrationExecutor

BEFORE = "0067_graduation_years_and_month"
FAVOURITE_EMOJI = "0068_favourite_emoji"


@pytest.fixture
def migrate(transactional_db):
    """Migrate the applications app for real, back or forth, and return its models."""

    def _migrate(name):
        target = [("applications", name)]
        MigrationExecutor(connection).migrate(target)
        return MigrationExecutor(connection).loader.project_state(target).apps

    yield _migrate
    executor = MigrationExecutor(connection)
    executor.migrate(executor.loader.graph.leaf_nodes("applications"))


def create_applications(apps, model_name, rows):
    """Create an application for each dict of values and return their pks."""
    model = apps.get_model("applications", model_name)
    pks = []
    for i, values in enumerate(rows):
        user = get_user_model().objects.create(email="user%d@example.com" % i, name="User")
        pks.append(model.objects.create(user_id=user.pk, under_age=False, **values).pk)
    return pks


def stored_values(apps, model_name, field, pks):
    values = dict(apps.get_model("applications", model_name).objects.values_list("pk", field))
    return [values[pk] for pk in pks]


def test_lenny_faces_are_cleared(migrate):
    pks = create_applications(migrate(BEFORE), "HackerApplication", [{"lennyface": "( ͡° ͜ʖ ͡°)"}, {}])
    apps = migrate(FAVOURITE_EMOJI)
    assert stored_values(apps, "HackerApplication", "favourite_emoji", pks) == ["", ""]
    apps = migrate(BEFORE)
    assert stored_values(apps, "HackerApplication", "lennyface", pks) == ["-.-", "-.-"]
