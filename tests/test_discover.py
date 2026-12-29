import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from applications.models import HackerApplication
from tests.flows.test_hacker import VALID_HACKER_FORM


def post_application(client, discover):
    resume = SimpleUploadedFile("cv.pdf", b"pdf content", content_type="application/pdf")
    data = {**VALID_HACKER_FORM, "resume": resume, "discover": discover}
    return client.post(reverse("dashboard"), data=data)


@pytest.mark.django_db
@pytest.mark.parametrize("discover", [["8"], ["1", "3", "7"]])
def test_form_saves_one_to_three_options(hacker_client, discover):
    client, user = hacker_client
    assert post_application(client, discover).status_code == 302
    assert HackerApplication.objects.get(user=user).discover == discover


@pytest.mark.django_db
@pytest.mark.parametrize("discover", [[], ["1", "2", "3", "4"], ["9"], ["0"]])
def test_form_rejects_none_too_many_or_unknown_options(hacker_client, discover):
    client, user = hacker_client
    response = post_application(client, discover)
    assert response.status_code == 200
    assert "discover" in response.context["form"].errors
    assert not HackerApplication.objects.filter(user=user).exists()
