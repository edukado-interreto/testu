from pathlib import Path

from decouple import AutoConfig, Config, Csv, RepositorySecret

from config.decouple import NamedEmail

config = Config(RepositorySecret()) if Path("/run/secrets/").exists() else AutoConfig()


CONFIG_DIR = Path(__file__).parent.parent
BASE_DIR = CONFIG_DIR.parent

SECRET_KEY = config("SECRET_KEY")
DEBUG = config("DEBUG", default=False, cast=bool)

ADMINS = config("ADMINS", cast=Csv(NamedEmail()), default=None)

TIME_ZONE = "Europe/Bratislava"

# Same locales as the Nuxt app (ui/i18n/i18n.config.ts)
LANGUAGE_CODE = "en"
LANGUAGES = [
    ("cs", "Čeština"),
    ("cy", "Cymraeg"),
    ("de", "Deutsch"),
    ("dsb", "Dolnoserbšćina"),
    ("en", "English"),
    ("eo", "Esperanto"),
    ("es", "Español"),
    ("fr", "Français"),
    ("ga", "Gaeilge"),
    ("hu", "Magyar"),
    ("lt", "Lietuvių"),
    ("pl", "Polski"),
    ("ru", "Русский"),
    ("sk", "Slovenčina"),
    ("uk", "Українська"),
]
LOCALE_PATHS = [BASE_DIR / "locale"]
LANGUAGE_COOKIE_NAME = "lang"  # set by the Nuxt app (ui/i18n/nuxti18n.ts)

# The Nuxt app, e.g. "https://www.testu.eu". Empty when it is served on the same
# origin as Django (dev proxy, see ui/nuxt.config.ts).
FRONTEND_URL = config("FRONTEND_URL", default="")

# Domain of the session, CSRF and language cookies, e.g. ".testu.eu" to share
# them between www.testu.eu (Nuxt) and api.testu.eu (Django).
COOKIE_DOMAIN = config("COOKIE_DOMAIN", default=None)
SESSION_COOKIE_DOMAIN = CSRF_COOKIE_DOMAIN = LANGUAGE_COOKIE_DOMAIN = COOKIE_DOMAIN

AUTH_USER_MODEL = "core.User"
AUTHENTICATION_BACKENDS = ["apps.core.auth.EmailBackend"]

LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "/"  # relative to FRONTEND_URL, see apps.core.views.LoginView

ACCOUNT_ADAPTER = "apps.core.auth.CustomAdapter"
ACCOUNT_AUTHENTICATION_METHOD = "email"
ACCOUNT_USER_DISPLAY = lambda user: user.__str__()
ACCOUNT_USERNAME_REQUIRED = False
ACCOUNT_EMAIL_REQUIRED = True
ACCOUNT_EMAIL_VERIFICATION = "mandatory"
ACCOUNT_EMAIL_SUBJECT_PREFIX = ""

DEFAULT_FROM_EMAIL = config("DEFAULT_FROM_EMAIL", default="Testu team <testu@ikso.net>")
SERVER_EMAIL = DEFAULT_FROM_EMAIL  # For mail_admins()
EMAIL_SUBJECT_PREFIX = ""  # Instead of "[Django] "

EMAIL_BACKEND = config(
    "EMAIL_BACKEND", default="django.core.mail.backends.console.EmailBackend"
)

if "emaillabs" in EMAIL_BACKEND:
    ANYMAIL = {
        "EMAILLABS_SMTP_ACCOUNT": config("EMAILLABS_SMTP_ACCOUNT"),
        "EMAILLABS_APP_KEY": config("EMAILLABS_APP_KEY"),
        "EMAILLABS_SECRET_KEY": config("EMAILLABS_SECRET_KEY"),
    }

STATICFILES_DIRS = [CONFIG_DIR / "static"]
STATIC_URL = "/assets/static/"
STATIC_ROOT = config("STATIC_ROOT", default=str(BASE_DIR / "assets/static/"))
MEDIA_URL = "/assets/media/"
MEDIA_ROOT = config("MEDIA_ROOT", default=str(BASE_DIR / "assets/media/"))

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

SITE_ID = config("SITE_ID", cast=int, default=1)
USE_X_FORWARDED_HOST = True
ALLOWED_HOSTS = config("ALLOWED_HOSTS", cast=Csv(), default="")
CSRF_TRUSTED_ORIGINS = config(
    "CSRF_TRUSTED_ORIGINS", cast=Csv(), default="http://localhost"
)
CORS_ALLOWED_ORIGINS = config("CORS_ALLOWED_ORIGINS", cast=Csv(), default="")
CORS_ALLOW_ALL_ORIGINS = config("CORS_ALLOW_ALL_ORIGINS", cast=bool, default=False)
CORS_ALLOW_CREDENTIALS = config("CORS_ALLOW_CREDENTIALS", cast=bool, default=False)

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.sites",  # migrate socialaccount zero
    "django.contrib.messages",
    "django_extensions",
    "django_filters",
    "rest_framework",
    "dj_rest_auth",
    "dj_rest_auth.registration",
    "corsheaders",
    "django.contrib.staticfiles",
    "apps.core",
    "apps.exercises",
    # allauth is at the end so that we can easily override its templates
    "allauth",
    "allauth.account",
    "allauth.socialaccount",
]

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "allauth.account.middleware.AccountMiddleware",
]


TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]


DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": config("POSTGRES_DB", default="testu"),
        "USER": config("POSTGRES_USER", default="testu"),
        "PASSWORD": config("POSTGRES_PASSWORD"),
        "HOST": config("POSTGRES_HOST", default="postgres"),
        "PORT": config("POSTGRES_PORT", cast=int, default=5432),
        "ATOMIC_REQUESTS": True,
    }
}


AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.SessionAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticatedOrReadOnly",
    ],
    "DEFAULT_FILTER_BACKENDS": [
        "django_filters.rest_framework.DjangoFilterBackend",
        "rest_framework.filters.SearchFilter",
        "rest_framework.filters.OrderingFilter",
    ],
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.LimitOffsetPagination",
    "PAGE_SIZE": 300,
}
# Authentication is done with the Django session only (login page:
# apps.core.views.LoginView). No auth token nor JWT.
REST_AUTH = {
    "SESSION_LOGIN": True,
    "TOKEN_MODEL": None,
    "USER_DETAILS_SERIALIZER": "apps.core.serializers.UserSerializer",
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
