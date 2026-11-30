from urllib.parse import unquote_plus

import pytest
from allauth.account.models import EmailAddress, EmailConfirmationHMAC
from django.contrib.auth.models import AnonymousUser
from rest_framework.exceptions import ValidationError
from rest_framework.test import APIRequestFactory

from apps.core.auth import CustomAdapter, EmailBackend
from apps.core.factories import PASSWORD
from apps.core.mail.utils import nested_urlencode
from apps.core.permissions import IsAdminUserOrReadOnly
from apps.core.utils import CHARS, get_url, long_id
from apps.core.validators import six_digits
from config.decouple import NamedEmail


@pytest.mark.parametrize("value", ["000000", "123456", "999999"])
def test_six_digits_valid(value):
    six_digits(value)


@pytest.mark.parametrize("value", ["", "12345", "1234567", "12345a", "what?!"])
def test_six_digits_invalid(value):
    with pytest.raises(ValidationError, match="not 6 digits"):
        six_digits(value)


def test_get_url(rf):
    request = rf.get("/some/path/?query=1")
    assert get_url(request) == "http://testserver/some/path/"


@pytest.mark.parametrize("length", [1, 7, 20])
def test_long_id(length):
    lid = long_id(length)
    assert len(lid) == length
    assert set(lid) <= set(CHARS)


def test_long_id_without_ambiguous_chars():
    assert not {"i", "o"} & set(CHARS)


class TestNamedEmail:
    def test_tuple(self):
        assert NamedEmail()(" Name Surname <n@x.eu> ") == ("Name Surname", "n@x.eu")

    def test_dict(self):
        result = NamedEmail(dict)("Name <n@x.eu>")
        assert result == {"name": "Name", "email": "n@x.eu"}

    def test_no_match(self):
        assert NamedEmail()("n@x.eu") == ()


def test_nested_urlencode():
    params = {
        "to": {"a@eg.tld": "", "b@eg.tld": {"vars": {"name": "b"}}},
        "files": [{"name": "f.txt"}],
        "subject": "Hi",
    }
    assert unquote_plus(nested_urlencode(params)) == (
        "to[a@eg.tld]=&to[b@eg.tld][vars][name]=b&files[0][name]=f.txt&subject=Hi"
    )


@pytest.mark.django_db
class TestEmailBackend:
    backend = EmailBackend()

    def test_authenticate_with_username(self, rf, user):
        authenticated = self.backend.authenticate(
            rf.get("/"), username=user.email.upper(), password=PASSWORD
        )
        assert authenticated == user

    def test_authenticate_with_email_kwarg(self, rf, user):
        authenticated = self.backend.authenticate(
            rf.get("/"), email=user.email, password=PASSWORD
        )
        assert authenticated == user

    def test_no_username(self, rf):
        assert self.backend.authenticate(rf.get("/"), password=PASSWORD) is None

    def test_wrong_password(self, rf, user):
        request = rf.get("/")
        assert (
            self.backend.authenticate(request, username=user.email, password="x")
            is None
        )

    def test_unknown_user(self, rf):
        request = rf.get("/")
        assert (
            self.backend.authenticate(request, username="no@one.eu", password="x")
            is None
        )

    def test_inactive_user(self, rf, user_factory):
        user = user_factory(is_active=False)
        request = rf.get("/")
        assert (
            self.backend.authenticate(request, username=user.email, password=PASSWORD)
            is None
        )


@pytest.mark.django_db
def test_custom_adapter_confirmation_url(rf, user, frontend_site):
    address = EmailAddress.objects.create(user=user, email=user.email)
    confirmation = EmailConfirmationHMAC(address)
    url = CustomAdapter().get_email_confirmation_url(rf.get("/"), confirmation)
    assert url == f"https://www.testu.eu/verify/{confirmation.key}"


@pytest.mark.django_db
class TestIsAdminUserOrReadOnly:
    permission = IsAdminUserOrReadOnly()

    @pytest.mark.parametrize("method", ["get", "head", "options"])
    def test_safe_methods_allowed_for_anyone(self, method):
        request = getattr(APIRequestFactory(), method)("/")
        request.user = AnonymousUser()
        assert self.permission.has_permission(request, None)

    @pytest.mark.parametrize("method", ["post", "put", "patch", "delete"])
    def test_unsafe_methods(self, method, user, staff):
        request = getattr(APIRequestFactory(), method)("/")
        request.user = AnonymousUser()
        assert not self.permission.has_permission(request, None)
        request.user = user
        assert not self.permission.has_permission(request, None)
        request.user = staff
        assert self.permission.has_permission(request, None)
