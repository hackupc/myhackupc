import json

import pytest
from django.contrib.staticfiles import finders
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from applications.models import APP_CONFIRMED, DraftApplication, HackerApplication
from applications.validators import validate_emoji
from stats.views import get_stats
from tests.factories import HackerApplicationFactory
from tests.flows.test_hacker import VALID_HACKER_FORM

LONGEST_EMOJI = "\U0001f469\U0001f3fb\u200d\u2764\ufe0f\u200d\U0001f48b\u200d\U0001f468\U0001f3ff"


@pytest.mark.parametrize(
    "emoji",
    [
        "🚀",
        "\u2764",  # Heart without variation selector
        "\u2764\ufe0f",
        "\U0001f44d\U0001f3fd",  # Skin tone
        "\U0001f468\u200d\U0001f469\u200d\U0001f467\u200d\U0001f466",  # Family
        "\U0001f3f3\ufe0f\u200d\U0001f308",  # Rainbow flag
        "\U0001f1ea\U0001f1f8",  # Spain
        "\U0001f3f4\U000e0067\U000e0062\U000e0073\U000e0063\U000e0074\U000e007f",  # Scotland
        "1\ufe0f\u20e3",  # Keycap
        "#\ufe0f\u20e3",
        LONGEST_EMOJI,
    ],
)
def test_single_emoji_is_valid(emoji):
    validate_emoji(emoji)


@pytest.mark.parametrize(
    "value",
    [
        "( ͡° ͜ʖ ͡°)",
        "-.-",
        ":)",
        "ツ",
        "◕‿◕",
        "a",
        "1",
        "#",
        "🚀🚀",
        "🚀 🔥",
        "🚀a",
        "🚀\n",
        "\U0001f1ea",  # Half a flag
        "\U0001f1ea\U0001f1f8\U0001f1eb\U0001f1f7",  # Two flags
        "\u200d",
        "\U0001f468\u200d",
        "\ufe0f",
    ],
)
def test_anything_else_is_rejected(value):
    with pytest.raises(ValidationError):
        validate_emoji(value)


def post_application(client, **changes):
    resume = SimpleUploadedFile("cv.pdf", b"pdf content", content_type="application/pdf")
    data = {**VALID_HACKER_FORM, "resume": resume, **changes}
    return client.post(reverse("dashboard"), data=data)


@pytest.mark.django_db
def test_form_saves_the_longest_emoji(hacker_client):
    client, user = hacker_client
    assert post_application(client, favourite_emoji=LONGEST_EMOJI).status_code == 302
    assert HackerApplication.objects.get(user=user).favourite_emoji == LONGEST_EMOJI


@pytest.mark.django_db
@pytest.mark.parametrize("value", ["", "( ͡° ͜ʖ ͡°)", "🚀🔥"])
def test_form_rejects_anything_but_one_emoji(hacker_client, value):
    client, user = hacker_client
    response = post_application(client, favourite_emoji=value)
    assert response.status_code == 200
    assert "favourite_emoji" in response.context["form"].errors
    assert not HackerApplication.objects.filter(user=user).exists()


@pytest.mark.django_db
def test_old_draft_with_lennyface_still_loads(hacker_client):
    client, user = hacker_client
    draft = DraftApplication(user=user)
    draft.save_dict({"lennyface": "-.-", "origin": "Barcelona, Barcelona, Spain"})
    draft.save()
    form = client.get(reverse("dashboard")).context["form"]
    assert form["origin"].value() == "Barcelona, Barcelona, Spain"
    assert form["favourite_emoji"].value() == ""


@pytest.mark.django_db
def test_stats_ignore_applications_without_emoji():
    HackerApplicationFactory(favourite_emoji="")
    HackerApplicationFactory(favourite_emoji="🚀", status=APP_CONFIRMED)
    data = json.loads(get_stats(HackerApplication).content)
    assert data["emoji"] == [{"emoji": "🚀", "applications": 1}]
    assert data["emoji_confirmed"] == [{"emoji": "🚀", "applications": 1}]


def test_every_emoji_of_the_picker_is_valid():
    with open(finders.find("lib/emoji-picker-element/data.json")) as f:
        for item in json.load(f):
            for emoji in [item["emoji"]] + [skin["emoji"] for skin in item.get("skins", [])]:
                validate_emoji(emoji)
                assert len(emoji) <= HackerApplication._meta.get_field("favourite_emoji").max_length
