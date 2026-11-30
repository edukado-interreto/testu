from http import HTTPStatus

import pytest
from django.urls import reverse

URL = reverse("login")
PASSWORD = "correct horse battery staple"


@pytest.fixture()
def account(user_factory):
    user = user_factory(is_active=True)
    user.set_password(PASSWORD)
    user.save()
    return user


@pytest.mark.django_db
class TestLoginView:
    def test_get_form(self, client):
        response = client.get(URL, {"next": "/en/exam/3"})
        assert response.status_code == HTTPStatus.OK
        assert response.context["next"] == "/en/exam/3"
        assert "no-store" in response.headers["Cache-Control"]

    def test_external_next_is_ignored(self, client):
        response = client.get(URL, {"next": "https://evil.example.com/"})
        assert response.context["next"] == ""

    def test_wrong_password(self, client, account):
        data = {"username": account.email, "password": "wrong"}
        response = client.post(URL, data)
        assert response.status_code == HTTPStatus.OK
        assert response.context["form"].non_field_errors()
        assert "sessionid" not in response.cookies

    def test_login_opens_session(self, client, account):
        data = {"username": account.email.upper(), "password": PASSWORD}
        response = client.post(f"{URL}?next=/en/exam/3", data)
        assert response.status_code == HTTPStatus.FOUND
        assert response.headers["Location"] == "/en/exam/3"
        assert "sessionid" in response.cookies
        assert int(client.session["_auth_user_id"]) == account.pk

    def test_redirect_to_frontend(self, client, account, settings):
        settings.FRONTEND_URL = "https://www.testu.eu"
        data = {"username": account.email, "password": PASSWORD}
        response = client.post(f"{URL}?next=/fr/exam/3", data)
        assert response.headers["Location"] == "https://www.testu.eu/fr/exam/3"

    def test_logged_in_user_is_redirected(self, client, account):
        client.force_login(account)
        response = client.get(URL, {"next": "/fr/"})
        assert response.status_code == HTTPStatus.FOUND
        assert response.headers["Location"] == "/fr/"

    def test_language_from_nuxt_cookie(self, client):
        client.cookies["lang"] = "eo"
        response = client.get(URL)
        content = response.content.decode()
        assert '<html lang="eo">' in content
        assert "Ensaluti" in content
        assert 'href="/eo/signup"' in content
