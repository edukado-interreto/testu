import pytest
from django.contrib.sites.models import Site
from pytest_factoryboy import register
from rest_framework.test import APIClient

from apps.core.factories import UserFactory
from apps.core.models import User
from apps.exercises.factories import (
    ExamFactory,
    ExerciseFactory,
    SubmissionFactory,
    TagFactory,
)

register(UserFactory)  # fixtures: user & user_factory
register(TagFactory)  # fixtures: tag & tag_factory
register(ExerciseFactory)  # fixtures: exercise & exercise_factory
register(ExamFactory)  # fixtures: exam & exam_factory
register(SubmissionFactory)  # fixtures: submission & submission_factory


@pytest.fixture(autouse=True)
def media_root(settings, tmp_path):
    """Uploaded files go to a temporary directory."""
    settings.MEDIA_ROOT = tmp_path / "media"


@pytest.fixture
def frontend_site(db):
    """Site used by CustomAdapter to build the links sent by email."""
    return Site.objects.create(name="frontend", domain="https://www.testu.eu")


@pytest.fixture
def staff(user_factory):
    return user_factory(is_staff=True)


class UserAPIClient(APIClient):
    user: User | None = None


@pytest.fixture
def client():
    return UserAPIClient()


@pytest.fixture
def logged_client(client, user):
    client.force_authenticate(user)
    client.user = user
    return client
