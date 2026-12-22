import pytest
from django.urls import reverse

from applications.models import DraftApplication


def save_draft(client, data):
    assert client.post(reverse("save_draft"), data=data).status_code == 200


def restored_form(client):
    return client.get(reverse("dashboard")).context["form"]


def checked_options(form, name):
    return [str(option.data["value"]) for option in form[name] if option.data["selected"]]


@pytest.mark.django_db
def test_hacker_draft_keeps_every_discover_option(hacker_client):
    client, user = hacker_client
    save_draft(client, {"discover": ["1", "3"], "degree": "Physics", "first_timer": "True"})
    assert DraftApplication.objects.get(user=user).get_dict() == {
        "discover": ["1", "3"],
        "degree": "Physics",
        "first_timer": "True",
    }
    form = restored_form(client)
    assert checked_options(form, "discover") == ["1", "3"]
    assert form["degree"].value() == "Physics"
    assert checked_options(form, "first_timer") == ["True"]


@pytest.mark.django_db
def test_mentor_draft_keeps_attendance_and_editions(mentor_client):
    client, user = mentor_client
    save_draft(client, {"attendance": ["0", "2"], "which_hack": ["3"], "company": "ACME"})
    assert DraftApplication.objects.get(user=user).get_dict() == {
        "attendance": ["0", "2"],
        "which_hack": ["3"],
        "company": "ACME",
    }
    form = restored_form(client)
    assert checked_options(form, "attendance") == ["0", "2"]
    assert checked_options(form, "which_hack") == ["3"]
    assert form["company"].value() == "ACME"


@pytest.mark.django_db
@pytest.mark.parametrize("stored, expected", [("3", ["3"]), (3, ["3"]), (0, [])])
def test_old_draft_with_a_single_discover_option(hacker_client, stored, expected):
    client, user = hacker_client
    draft = DraftApplication(user=user)
    draft.save_dict({"discover": stored, "degree": "Physics"})
    draft.save()
    form = restored_form(client)
    assert form["degree"].value() == "Physics"
    assert checked_options(form, "discover") == expected


@pytest.mark.django_db
def test_mentor_draft_keeps_occupation(mentor_client):
    client, _ = mentor_client
    save_draft(client, {"occupation": "BOTH", "company": "ACME"})
    assert checked_options(restored_form(client), "occupation") == ["BOTH"]


@pytest.mark.django_db
@pytest.mark.parametrize("stored", ["True", False])
def test_old_mentor_draft_with_study_work_still_loads(mentor_client, stored):
    client, user = mentor_client
    draft = DraftApplication(user=user)
    draft.save_dict({"study_work": stored, "company": "ACME"})
    draft.save()
    form = restored_form(client)
    assert form["company"].value() == "ACME"
    assert checked_options(form, "occupation") == []
