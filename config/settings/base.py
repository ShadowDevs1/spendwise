"""Shared settings for every environment (D19, D2-D3, T18, T22).

Environment-specific values live in dev.py and prod.py. Secrets are read from
environment variables (or a local .env file) and are never committed (SR-7).
"""
from pathlib import Path

from decouple import config

# BASE_DIR is the folder that contains manage.py
BASE_DIR = Path(__file__).resolve().parent.parent.parent

SECRET_KEY = config("DJANGO_SECRET_KEY")

# Needs a real value in production; dev.py supplies a local default.
ALLOWED_HOSTS = [h.strip() for h in config("DJANGO_ALLOWED_HOSTS", default="").split(",") if h.strip()]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Third party
    "django_tailwind_cli",
    # SpendWise apps (more are added in later phases)
    "apps.core",
    "apps.accounts",
    "apps.transactions",
    "apps.budgets",
    "apps.goals",
    "apps.reports",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "apps.core.context.currency",
            ],
        },
    },
]

# Custom user: email is the login, no username (D2, T5). This MUST be set before the first
# migration of the accounts app is applied to a database.
AUTH_USER_MODEL = "accounts.User"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# --- Locale and time (D19, BR-14) -------------------------------------------
LANGUAGE_CODE = "en"
TIME_ZONE = "Asia/Karachi"
USE_I18N = True
USE_TZ = True

# --- Static files ------------------------------------------------------------
STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"  # used by collectstatic in production

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# --- Tailwind (django-tailwind-cli, no Node.js needed) ------------------------
# Source file we edit (kept OUTSIDE static/ so collectstatic ignores it), and the built file the browser loads.
TAILWIND_CLI_SRC_CSS = "assets/css/source.css"
TAILWIND_CLI_DIST_CSS = "css/tailwind.css"
# Pinned so every machine builds identical CSS (T30).
TAILWIND_CLI_VERSION = "4.1.18"

# --- SpendWise business constants (D18, BR-13) ----------------------------------
DEFAULT_CURRENCY = "PKR"
SUPPORTED_CURRENCIES = ["PKR", "USD", "EUR", "GBP", "AED", "SAR"]

# --- Sign-in until Phase 5B ----------------------------------------------------------
# The real login/register pages are Phase 5B. Until then SpendWise pages use the built-in
# admin sign-in form (it works with the email-based user). Replace in Phase 5B.
LOGIN_URL = "/admin/login/"
LOGIN_REDIRECT_URL = "/"
