from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.forms import UserCreationForm as DjangoUserCreationForm
from django.utils.translation import gettext_lazy as _


class UserCreationForm(DjangoUserCreationForm):
    email = forms.EmailField(
        label=_("Email"),
        max_length=254,
        widget=forms.EmailInput(attrs={"autocomplete": "email"}),
    )

    class Meta:
        fields = ["username", "email"]


class LoginForm(AuthenticationForm):
    """
    Django's AuthenticationForm with an email input.

    The field keeps the name `username` (USERNAME_FIELD is `email` on our User
    model) so the parent's clean(), error messages and authenticate() call work
    unchanged with apps.core.auth.EmailBackend.
    """

    username = forms.EmailField(
        label=_("E-mail"),
        widget=forms.EmailInput(attrs={"autofocus": True, "autocomplete": "username"}),
    )

    def get_invalid_login_error(self):
        # The model's verbose_name isn't translated; this msgid is in Django's catalog.
        return forms.ValidationError(
            self.error_messages["invalid_login"],
            code="invalid_login",
            params={"username": _("email address")},
        )
