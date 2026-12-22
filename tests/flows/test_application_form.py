import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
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
from tests.flows.test_hacker import VALID_HACKER_FORM
from tests.flows.test_mentor import VALID_MENTOR_FORM
from tests.flows.test_volunteer import VALID_VOLUNTEER_FORM

APPLICANTS = [
    (UserFactory, HackerApplicationFactory),
    (VolunteerUserFactory, VolunteerApplicationFactory),
    (MentorUserFactory, MentorApplicationFactory),
]
FORMS = [
    (UserFactory, VALID_HACKER_FORM),
    (VolunteerUserFactory, VALID_VOLUNTEER_FORM),
    (MentorUserFactory, VALID_MENTOR_FORM),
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


def post(client, url_name, data, resume=True, ajax=True):
    if resume:
        data = {**data, "resume": SimpleUploadedFile("cv.pdf", b"pdf content", content_type="application/pdf")}
    headers = {"HTTP_X_REQUESTED_WITH": "XMLHttpRequest"} if ajax else {}
    return client.post(reverse(url_name), data=data, **headers)


@pytest.mark.django_db
@pytest.mark.parametrize("user_factory,data", FORMS)
def test_ajax_submit_returns_errors_and_then_redirect(client, user_factory, data):
    user = user_factory()
    client.force_login(user)
    response = post(client, "dashboard", {**data, "origin": "Nowhere"})
    assert response.status_code == 400
    assert response.json() == {
        "errors": {"origin": ["Please select one of the dropdown options and don't forget to add commas"]}
    }
    assert not type(user).objects.get(pk=user.pk).have_application()

    response = post(client, "dashboard", data)
    assert response.status_code == 200
    assert response.json() == {"redirect": reverse("root")}
    assert type(user).objects.get(pk=user.pk).have_application()
    # the success message is shown in the page after the redirect
    response = client.get(response.json()["redirect"], follow=True)
    assert [message.level_tag for message in response.context["messages"]] == ["success"]


@pytest.mark.django_db
def test_ajax_submit_reports_missing_resume(hacker_client):
    client, _ = hacker_client
    response = post(client, "dashboard", VALID_HACKER_FORM, resume=False)
    assert response.status_code == 400
    assert response.json() == {"errors": {"resume": ["This field is required."]}}


@pytest.mark.django_db
def test_ajax_edit_returns_errors_and_then_redirect(hacker_client):
    client, user = hacker_client
    HackerApplicationFactory(user=user, degree="Old degree")
    response = post(client, "application", {**VALID_HACKER_FORM, "phone_number": "abc"})
    assert response.status_code == 400
    assert list(response.json()["errors"]) == ["phone_number"]

    response = post(client, "application", VALID_HACKER_FORM)
    assert response.status_code == 200
    assert response.json() == {"redirect": reverse("application")}
    user.hackerapplication_application.refresh_from_db()
    assert user.hackerapplication_application.degree == VALID_HACKER_FORM["degree"]
    content = client.get(reverse("application")).content.decode()
    assert "Application changes saved successfully!" in content


@pytest.mark.django_db
@pytest.mark.parametrize("url_name,redirect", [("dashboard", "root"), ("application", "application")])
def test_non_ajax_submit_renders_errors_and_redirects(hacker_client, url_name, redirect):
    client, user = hacker_client
    if url_name == "application":
        HackerApplicationFactory(user=user)
    response = post(client, url_name, {**VALID_HACKER_FORM, "origin": "Nowhere"}, ajax=False)
    assert response.status_code == 200
    assert "text/html" in response["Content-Type"]
    assert list(response.context["form"].errors) == ["origin"]

    response = post(client, url_name, VALID_HACKER_FORM, ajax=False)
    assert response.status_code == 302
    assert response["Location"] == reverse(redirect)


@pytest.mark.django_db
def test_ajax_submit_with_expired_session(client):
    response = post(client, "dashboard", VALID_HACKER_FORM)
    assert response.status_code == 302
    assert reverse("account_login") in response["Location"]
    assert post(client, "application", VALID_HACKER_FORM).status_code == 403
