from datetime import UTC

from django.contrib.auth.hashers import make_password
from factory import LazyFunction
from factory.django import DjangoModelFactory

from apps.core.models import User
from apps.core.tests.utils import fake_attr

PASSWORD = "change-me!"


class UserFactory(DjangoModelFactory):
    class Meta:
        model = User

    username = fake_attr("unique.user_name")
    email = fake_attr("unique.email")
    date_joined = fake_attr("date_time_this_year", tzinfo=UTC)
    # Hashed here: factory.django.Password gets hashed twice by pytest-factoryboy
    password = LazyFunction(lambda: make_password(PASSWORD))
