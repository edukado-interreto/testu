import os

# Tests must run without a .env file (e.g. in CI), but need PostgreSQL:
# some migrations use raw SQL.
os.environ.setdefault("SECRET_KEY", "testing-secret-key-which-is-long-enough-for-hs256")
os.environ.setdefault("POSTGRES_PASSWORD", "testu")

from .base import *

PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
ADMINS = [("Admin", "admin@testu.eu")]
