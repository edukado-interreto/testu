from urllib.parse import urljoin

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth import views as auth_views
from rest_framework.generics import DestroyAPIView
from rest_framework.permissions import IsAuthenticated

from .forms import LoginForm

User = get_user_model()


class LoginView(auth_views.LoginView):
    """
    Server-rendered login page for the Nuxt app: it opens the Django session
    used by the API (DRF SessionAuthentication).

    `?next=` must be a path of the Nuxt app (e.g. `/en/exam/3`); it is validated
    by Django (no open redirect) then prefixed with FRONTEND_URL.
    """

    form_class = LoginForm
    template_name = "auth/login.html"
    redirect_authenticated_user = True

    def get_success_url(self):
        return urljoin(settings.FRONTEND_URL, super().get_success_url())

    def get_context_data(self, **kwargs):
        return super().get_context_data(frontend_url=settings.FRONTEND_URL, **kwargs)


class DeleteAccount(DestroyAPIView):
    permission_classes = [IsAuthenticated]

    class Meta:
        model = User

    def get_object(self):
        return self.request.user
