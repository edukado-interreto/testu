from datetime import timedelta

import pytest
from django.http import Http404
from freezegun import freeze_time

from apps.core.models import OneTimeCode, User

pytestmark = pytest.mark.django_db


class TestUserManager:
    def test_create_user(self):
        user = User.objects.create_user(email="Someone@EXAMPLE.com", password="pwd")
        assert user.email == "Someone@example.com"
        assert user.check_password("pwd")
        assert user.is_active
        assert not user.is_staff
        assert not user.is_superuser

    def test_create_superuser(self):
        user = User.objects.create_superuser(email="admin@example.com", password="pwd")
        assert user.is_staff
        assert user.is_superuser


class TestUser:
    def test_str_and_names(self, user):
        assert str(user) == user.email
        assert user.get_full_name() == user.email
        assert user.get_short_name() == user.email

    def test_clean_normalizes_email(self, user_factory):
        user = user_factory.build(email="Someone@EXAMPLE.com")
        user.clean()
        assert user.email == "Someone@example.com"

    def test_data_defaults_to_empty_dict(self, user):
        assert user.data == {}


class TestOneTimeCode:
    def test_generate(self, user):
        otp = OneTimeCode.generate(user)
        assert otp.user == user
        assert len(otp.code) == 6
        assert otp.code.isdigit()

    def test_validate_activates_user(self, user_factory):
        user = user_factory(is_active=False)
        otp = OneTimeCode.generate(user)
        assert OneTimeCode.validate(user, otp.code) == user
        user.refresh_from_db()
        assert user.is_active
        assert not OneTimeCode.objects.filter(pk=otp.pk).exists()

    def test_validate_wrong_code(self, user):
        otp = OneTimeCode.generate(user)
        wrong_code = f"{(int(otp.code) + 1) % 1_000_000:06}"
        with pytest.raises(Http404):
            OneTimeCode.validate(user, wrong_code)

    def test_validate_expired_code(self, user_factory):
        user = user_factory(is_active=False)
        with freeze_time() as frozen_time:
            otp = OneTimeCode.generate(user)
            frozen_time.tick(timedelta(minutes=11))
            with pytest.raises(Http404):
                OneTimeCode.validate(user, otp.code)
        user.refresh_from_db()
        assert not user.is_active
