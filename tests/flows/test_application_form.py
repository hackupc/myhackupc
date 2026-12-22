import pytest
from django.urls import reverse
from django.utils import timezone

from applications.models import APP_INVITED
from tests.factories import (
    HackerApplicationFactory,
    MentorApplicationFactory,
    MentorUserFactory,
    UserFactory,
    VolunteerApplicationFactory,
    VolunteerUserFactory,
)

APPLICANTS = [
    (UserFactory, HackerApplicationFactory),
    (VolunteerUserFactory, VolunteerApplicationFactory),
    (MentorUserFactory, MentorApplicationFactory),
]
COUNTDOWN = 'id="application_countdown"'
GUIDE = 'class="application-guide"'


@pytest.fixture(autouse=True)
def open_applications(settings):
    """Different deadline for each kind of applicant, all of them in the future."""
    now = timezone.now()
    settings.HACKATHON_APP_DEADLINE = now + timezone.timedelta(days=10, hours=1)
    settings.VOLUNTEER_APP_DEADLINE = now + timezone.timedelta(days=20, hours=1)
    settings.MENTOR_APP_DEADLINE = now + timezone.timedelta(days=30, hours=1)


@pytest.mark.django_db
@pytest.mark.parametrize("applicant,days", zip(APPLICANTS, (10, 20, 30)))
def test_countdown_when_applying_and_editing(client, applicant, days):
    user_factory, application_factory = applicant
    user = user_factory()
    client.force_login(user)
    response = client.get(reverse("dashboard"))
    assert response.content.decode().count(COUNTDOWN) == 1
    assert f"+ {days} * 3600 * 24" in response.content.decode()

    application_factory(user=user)
    response = client.get(reverse("application"))
    assert response.content.decode().count(COUNTDOWN) == 1
    assert f"+ {days} * 3600 * 24" in response.content.decode()


@pytest.mark.django_db
def test_no_countdown_nor_guide_when_application_cannot_be_edited(hacker_client):
    client, user = hacker_client
    application = HackerApplicationFactory(user=user)
    application.submission_date = timezone.now() - timezone.timedelta(hours=3)
    application.save()
    content = client.get(reverse("application")).content.decode()
    assert COUNTDOWN not in content
    assert GUIDE not in content


@pytest.mark.django_db
def test_invited_hacker_dashboard_keeps_its_own_countdown(hacker_client):
    client, user = hacker_client
    HackerApplicationFactory(user=user, status=APP_INVITED)
    content = client.get(reverse("dashboard")).content.decode()
    assert "This invite expires in" in content
    assert COUNTDOWN not in content


@pytest.mark.django_db
def test_guide_is_only_for_hackers(hacker_client):
    client, _ = hacker_client
    assert GUIDE in client.get(reverse("dashboard")).content.decode()
    client.force_login(MentorUserFactory())
    assert GUIDE not in client.get(reverse("dashboard")).content.decode()
