import re
from http import HTTPStatus

import pytest
from allauth.account.models import EmailAddress
from django.urls import reverse
from rest_framework.test import APIClient

from apps.core.factories import PASSWORD
from apps.core.models import User

pytestmark = pytest.mark.django_db

SESSION_COOKIE = "sessionid"


@pytest.fixture
def verified_user(user):
    EmailAddress.objects.create(
        user=user, email=user.email, verified=True, primary=True
    )
    return user


class TestLogin:
    """dj-rest-auth's endpoint, which opens a Django session (SESSION_LOGIN)."""

    url = reverse("auth:rest_login")

    def test_get_not_allowed(self, client):
        assert client.get(self.url).status_code == HTTPStatus.METHOD_NOT_ALLOWED

    def test_email_not_verified(self, client, user):
        response = client.post(self.url, {"email": user.email, "password": PASSWORD})
        assert response.status_code == HTTPStatus.BAD_REQUEST
        assert SESSION_COOKIE not in response.cookies

    def test_successful_login_opens_session(self, client, verified_user):
        user = verified_user
        response = client.post(self.url, {"email": user.email, "password": PASSWORD})
        # Neither token nor JWT: dj-rest-auth has nothing to return
        assert response.status_code == HTTPStatus.NO_CONTENT
        assert SESSION_COOKIE in response.cookies
        assert int(client.session["_auth_user_id"]) == user.pk

    def test_login_is_case_insensitive(self, client, verified_user):
        email = verified_user.email.upper()
        response = client.post(self.url, {"email": email, "password": PASSWORD})
        assert response.status_code == HTTPStatus.NO_CONTENT

    def test_wrong_password(self, client, verified_user):
        data = {"email": verified_user.email, "password": "wrong"}
        response = client.post(self.url, data)
        assert response.status_code == HTTPStatus.BAD_REQUEST
        assert SESSION_COOKIE not in response.cookies

    def test_inactive_user(self, client, verified_user):
        verified_user.is_active = False
        verified_user.save()
        data = {"email": verified_user.email, "password": PASSWORD}
        response = client.post(self.url, data)
        assert response.status_code == HTTPStatus.BAD_REQUEST

    def test_session_authenticates_next_requests(self, client, verified_user):
        user = verified_user
        client.post(self.url, {"email": user.email, "password": PASSWORD})
        response = client.get(reverse("auth:rest_user_details"))
        assert response.status_code == HTTPStatus.OK
        assert response.data["email"] == user.email

    def test_logout_ends_session(self, client, verified_user):
        user = verified_user
        client.post(self.url, {"email": user.email, "password": PASSWORD})
        response = client.post(reverse("auth:rest_logout"))
        assert response.status_code == HTTPStatus.OK
        details = client.get(reverse("auth:rest_user_details"))
        assert details.status_code == HTTPStatus.FORBIDDEN


class TestUserDetails:
    url = reverse("auth:rest_user_details")

    def test_user_logged_out(self, client):
        assert client.get(self.url).status_code == HTTPStatus.FORBIDDEN

    def test_user_logged_in(self, logged_client):
        user = logged_client.user
        response = logged_client.get(self.url)
        assert response.status_code == HTTPStatus.OK
        assert response.data == {
            "id": user.id,
            "email": user.email,
            "username": user.username,
            "data": {},
            "date_joined": user.date_joined.astimezone().isoformat(),
        }

    def test_update_data(self, logged_client):
        data = {"profiles": [{"name": "P2", "score": 3}]}
        response = logged_client.patch(self.url, {"data": data}, format="json")
        assert response.status_code == HTTPStatus.OK
        logged_client.user.refresh_from_db()
        assert logged_client.user.data == data

    @pytest.mark.parametrize("field", ["email", "username"])
    def test_read_only_fields(self, logged_client, field):
        user = logged_client.user
        response = logged_client.patch(self.url, {field: "new@example.com"})
        assert response.status_code == HTTPStatus.OK
        user.refresh_from_db()
        assert getattr(user, field) != "new@example.com"

    def test_unsafe_request_requires_csrf_token(self, user):
        client = APIClient(enforce_csrf_checks=True)
        client.force_login(user)
        response = client.patch(self.url, {"data": {}}, format="json")
        assert response.status_code == HTTPStatus.FORBIDDEN
        assert "CSRF" in response.data["detail"]


class TestDeleteAccount:
    url = reverse("delete_account")

    def test_logged_out(self, client):
        assert client.delete(self.url).status_code == HTTPStatus.FORBIDDEN

    def test_delete_own_account(self, logged_client, user_factory):
        other = user_factory()
        response = logged_client.delete(self.url)
        assert response.status_code == HTTPStatus.NO_CONTENT
        assert list(User.objects.all()) == [other]


@pytest.mark.usefixtures("frontend_site")
class TestRegister:
    url = reverse("rest_register")
    data = {"email": "e@example.com", "password1": PASSWORD, "password2": PASSWORD}

    def test_get_not_allowed(self, client):
        assert client.get(self.url).status_code == HTTPStatus.METHOD_NOT_ALLOWED

    def test_successful_register_and_verify(self, client, mailoutbox):
        response = client.post(self.url, self.data)
        assert response.status_code == HTTPStatus.CREATED

        user = User.objects.get(email="e@example.com")
        assert user.check_password(PASSWORD)
        assert user.username
        assert EmailAddress.objects.filter(user=user, verified=False).exists()

        assert len(mailoutbox) == 1
        assert mailoutbox[0].to == ["e@example.com"]
        assert mailoutbox[0].subject.strip() == "Welcome to TestU"
        match = re.search(r"https://www\.testu\.eu/verify/(\S+)", mailoutbox[0].body)
        assert match, "The link must point to the frontend"

        url = reverse("rest_verify_email")
        response = client.post(url, {"key": match.group(1)})
        assert response.status_code == HTTPStatus.OK
        assert EmailAddress.objects.filter(user=user, verified=True).exists()

    def test_fail_register_existing_email(self, client, verified_user, mailoutbox):
        data = {**self.data, "email": verified_user.email}
        response = client.post(self.url, data)
        assert response.status_code == HTTPStatus.BAD_REQUEST
        assert "email" in response.data
        assert not mailoutbox

    def test_fail_register_different_passwords(self, client, mailoutbox):
        response = client.post(self.url, {**self.data, "password2": "other-pwd!"})
        assert response.status_code == HTTPStatus.BAD_REQUEST
        assert not User.objects.exists()
        assert not mailoutbox

    def test_fail_register_common_password(self, client, mailoutbox):
        data = {**self.data, "password1": "12345678", "password2": "12345678"}
        response = client.post(self.url, data)
        assert response.status_code == HTTPStatus.BAD_REQUEST
        assert "password1" in response.data
        assert not User.objects.exists()
        assert not mailoutbox


class TestPasswordReset:
    url = reverse("auth:rest_password_reset")

    def test_send_reset_link(self, client, verified_user, mailoutbox):
        response = client.post(self.url, {"email": verified_user.email})
        assert response.status_code == HTTPStatus.OK
        assert len(mailoutbox) == 1
        assert mailoutbox[0].to == [verified_user.email]
        assert "/reset-password/" in mailoutbox[0].body

    def test_unknown_email_sends_nothing(self, client, mailoutbox):
        response = client.post(self.url, {"email": "nobody@example.com"})
        assert response.status_code == HTTPStatus.OK
        assert not mailoutbox
