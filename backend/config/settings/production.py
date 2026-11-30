from .base import *  # noqa
from .base import Csv, config

# www.testu.eu (Nuxt) and api.testu.eu (Django) share the session, CSRF and
# language cookies: they are same-site, so SameSite=Lax is enough.
FRONTEND_URL = config("FRONTEND_URL", default="https://www.testu.eu")
COOKIE_DOMAIN = config("COOKIE_DOMAIN", default=".testu.eu")
SESSION_COOKIE_DOMAIN = CSRF_COOKIE_DOMAIN = LANGUAGE_COOKIE_DOMAIN = COOKIE_DOMAIN

SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
LANGUAGE_COOKIE_SECURE = True
# CSRF_COOKIE_HTTPONLY stays False: the Nuxt app reads `csrftoken` to send the
# X-CSRFToken header.

CORS_ALLOWED_ORIGINS = config("CORS_ALLOWED_ORIGINS", cast=Csv(), default=FRONTEND_URL)
CORS_ALLOW_CREDENTIALS = True
CSRF_TRUSTED_ORIGINS = ["https://*.testu.eu"]

SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
