import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from applications.models import APP_CANCELLED, APP_CONFIRMED, APP_INVITED, APP_PENDING
from applications.models.mentor import MentorApplication
from tests.factories import MentorApplicationFactory

VALID_MENTOR_FORM = {
    "gender": "NA",
    "under_age": "False",
    "occupation": "STUDYING",
    "english_level": "3",
    "attendance": ["1"],
    "tshirt_size": "M",
    "diet": "None",
    "origin": "Barcelona, Barcelona, Spain",
    "linkedin": "https://www.linkedin.com/in/testmentor",
    "fluent": "Python, JavaScript",
    "experience": "5 years of software development.",
    "why_mentor": "I want to share my knowledge with students.",
    "participated": "HackUPC 2023",
    "terms_and_conditions": True,
    "degree": "Computer Science",
    "graduation_year": "2026",
    "graduation_month": "6",
    "first_timer": True,
    "lennyface": "( ͡° ͜ʖ ͡°)",
    "online": False,
}


@pytest.mark.django_db
def test_mentor_can_view_dashboard(mentor_client):
    client, user = mentor_client
    response = client.get(reverse("dashboard"))
    assert response.status_code == 200


@pytest.mark.django_db
def test_mentor_can_submit_application(mentor_client):
    client, user = mentor_client
    resume = SimpleUploadedFile("cv.pdf", b"pdf content", content_type="application/pdf")
    data = {**VALID_MENTOR_FORM, "resume": resume}
    response = client.post(reverse("dashboard"), data=data)
    if response.status_code != 302:
        print(response.context['form'].errors)
    assert response.status_code == 302
    assert MentorApplication.objects.filter(user=user, status=APP_PENDING).exists()
    assert MentorApplication.objects.get(user=user).graduation_month == 6


@pytest.mark.django_db
def test_mentor_graduation_month_required_for_2026(mentor_client):
    client, user = mentor_client
    data = {**VALID_MENTOR_FORM, "graduation_month": ""}
    response = client.post(reverse("dashboard"), data=data)
    assert response.status_code == 200
    assert "graduation_month" in response.context["form"].errors


@pytest.mark.django_db
def test_mentor_working_has_no_graduation_month(mentor_client):
    client, user = mentor_client
    resume = SimpleUploadedFile("cv.pdf", b"pdf content", content_type="application/pdf")
    data = {**VALID_MENTOR_FORM, "occupation": "WORKING", "company": "ACME", "resume": resume}
    response = client.post(reverse("dashboard"), data=data)
    assert response.status_code == 302
    assert MentorApplication.objects.get(user=user).graduation_month is None


@pytest.mark.django_db
def test_mentor_working_and_studying_keeps_both_answers(mentor_client):
    client, user = mentor_client
    resume = SimpleUploadedFile("cv.pdf", b"pdf content", content_type="application/pdf")
    data = {**VALID_MENTOR_FORM, "occupation": "BOTH", "company": "ACME", "resume": resume}
    response = client.post(reverse("dashboard"), data=data)
    assert response.status_code == 302
    app = MentorApplication.objects.get(user=user)
    assert (app.occupation, app.company, app.degree) == ("BOTH", "ACME", "Computer Science")
    assert (app.graduation_year, app.graduation_month) == (2026, 6)


@pytest.mark.django_db
@pytest.mark.parametrize(
    "occupation, missing",
    [
        ("WORKING", {"company"}),
        ("STUDYING", {"degree", "graduation_year"}),
        ("BOTH", {"company", "degree", "graduation_year"}),
        ("", {"occupation"}),
        ("NEITHER", {"occupation"}),
    ],
)
def test_mentor_required_fields_by_occupation(mentor_client, occupation, missing):
    client, user = mentor_client
    resume = SimpleUploadedFile("cv.pdf", b"pdf content", content_type="application/pdf")
    data = {
        **VALID_MENTOR_FORM,
        "occupation": occupation,
        "company": "",
        "degree": "",
        "graduation_year": "",
        "graduation_month": "",
        "resume": resume,
    }
    response = client.post(reverse("dashboard"), data=data)
    assert response.status_code == 200
    assert set(response.context["form"].errors) == missing


@pytest.mark.django_db
def test_mentor_both_requires_graduation_month_for_2026(mentor_client):
    client, user = mentor_client
    resume = SimpleUploadedFile("cv.pdf", b"pdf content", content_type="application/pdf")
    data = {
        **VALID_MENTOR_FORM,
        "occupation": "BOTH",
        "company": "ACME",
        "graduation_month": "",
        "resume": resume,
    }
    response = client.post(reverse("dashboard"), data=data)
    assert response.status_code == 200
    assert set(response.context["form"].errors) == {"graduation_month"}


@pytest.mark.django_db
def test_organizer_sees_mentor_occupation(director_client):
    client, _ = director_client
    app = MentorApplicationFactory(occupation="BOTH")
    response = client.get(reverse("mentor_detail", kwargs={"id": app.uuid_str}))
    assert response.status_code == 200
    assert "Occupation" in response.content.decode()
    assert "Both" in response.content.decode()


@pytest.mark.django_db
def test_mentor_cannot_submit_without_resume(mentor_client):
    client, user = mentor_client
    response = client.post(reverse("dashboard"), data=VALID_MENTOR_FORM)
    assert response.status_code == 200
    assert "resume" in response.context["form"].errors
    assert not MentorApplication.objects.filter(user=user).exists()


@pytest.mark.django_db
def test_mentor_can_cancel_invited(mentor_client):
    client, user = mentor_client
    app = MentorApplicationFactory(user=user, status=APP_INVITED)
    response = client.post(reverse("cancel_app", kwargs={"id": app.uuid_str}))
    assert response.status_code == 302
    app.refresh_from_db()
    assert app.status == APP_CANCELLED


@pytest.mark.django_db
def test_invited_mentor_can_confirm(mentor_client):
    client, user = mentor_client
    app = MentorApplicationFactory(user=user, status=APP_INVITED)
    response = client.get(reverse("confirm_app", kwargs={"id": app.uuid_str}))
    assert response.status_code == 302
    app.refresh_from_db()
    assert app.status == APP_CONFIRMED


@pytest.mark.django_db
def test_organizer_can_view_mentor_list(director_client):
    client, _ = director_client
    response = client.get(reverse("mentor_list"))
    assert response.status_code == 200
