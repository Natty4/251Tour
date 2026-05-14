"""Development settings."""
from .base import *

DEBUG = True

# Database - SQLite for development
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

# Cache - Dummy for development
# CACHES = {
#     "default": {
#         "BACKEND": "django.core.cache.backends.dummy.DummyCache",
#     }
# }

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        "LOCATION": "unique-dev",
    }
}

SILENCED_SYSTEM_CHECKS = ["django_ratelimit.E003"]

# Static & Media - Local storage
DEFAULT_FILE_STORAGE = "django.core.files.storage.FileSystemStorage"
# STATICFILES_STORAGE = "whitenoise.storage.CompressedManifestStaticFilesStorage"

# Email - Console backend
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

# Debug Toolbar
if DEBUG:
    INSTALLED_APPS += ["debug_toolbar"]
    MIDDLEWARE.insert(0, "debug_toolbar.middleware.DebugToolbarMiddleware")
    INTERNAL_IPS = ["127.0.0.1"]

# Celery - Run tasks synchronously in development
CELERY_TASK_ALWAYS_EAGER = True
CELERY_TASK_EAGER_PROPAGATES = True

# Logging level
LOGGING["loggers"]["Tour251"]["level"] = "DEBUG"
