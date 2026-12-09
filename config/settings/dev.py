"""Local development settings: SQLite, debug on, emails printed to the console."""
from decouple import config

from .base import *  # noqa: F401,F403
from .base import BASE_DIR

DEBUG = True

# A harmless default so the app can start before .env exists is NOT provided for
# SECRET_KEY on purpose; copy .env.example to .env (see README.md).
if not ALLOWED_HOSTS:  # noqa: F405
    ALLOWED_HOSTS = ["localhost", "127.0.0.1", "[::1]"]

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        # SQLITE_NAME lets Phase 5A start on a NEW file without touching the old db.sqlite3.
        "NAME": BASE_DIR / config("SQLITE_NAME", default="db.sqlite3"),
    }
}

EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
