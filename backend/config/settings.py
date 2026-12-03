import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR.parent / ".env")

SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "")
if not SECRET_KEY:
    raise ImproperlyConfigured("Set DJANGO_SECRET_KEY in the project root .env file.")
DEBUG = os.environ.get("DJANGO_DEBUG", "false").lower() == "true"
ALLOWED_HOSTS = os.environ.get("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "news",
    "assistance",
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "config.middleware.AdminCookieIsolationMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
ROOT_URLCONF = "config.urls"
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ]
        },
    }
]
WSGI_APPLICATION = "config.wsgi.application"
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.environ.get("POSTGRES_DB", "worldline"),
        "USER": os.environ.get("POSTGRES_USER", "worldline"),
        "PASSWORD": os.environ.get("POSTGRES_PASSWORD", ""),
        "HOST": os.environ.get("POSTGRES_HOST", "127.0.0.1"),
        "PORT": os.environ.get("POSTGRES_PORT", "5432"),
        "OPTIONS": {"connect_timeout": 3},
    }
}
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]
LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True
STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": ["rest_framework.authentication.SessionAuthentication"],
    "DEFAULT_THROTTLE_RATES": {"login": "10/minute", "register": "5/minute"},
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.AllowAny"],
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 20,
}
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG

CELERY_BROKER_URL = os.environ.get("CELERY_BROKER_URL", "redis://127.0.0.1:6379/0")
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_TASK_IGNORE_RESULT = True
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True
CELERY_WORKER_PREFETCH_MULTIPLIER = 1
CELERY_TASK_SOFT_TIME_LIMIT = 90
CELERY_TASK_TIME_LIMIT = 120
FEED_RETRY_BASE_SECONDS = 60
CELERY_BEAT_SCHEDULE = {
    "hourly-feeds": {
        "task": "news.tasks.dispatch_feeds",
        "schedule": 3600.0,
        "options": {"expires": 3600},
    },
}
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {"plain": {"format": "{asctime} {levelname} {name} {message}", "style": "{"}},
    "handlers": {"console": {"class": "logging.StreamHandler", "formatter": "plain"}},
    "loggers": {"news": {"handlers": ["console"], "level": "INFO", "propagate": False}},
}

# Local M3 is opt-in. Keys stay server-side; a model must be chosen explicitly.
AI_ENABLED = os.environ.get("AI_ENABLED", "false").lower() == "true"
BRAVE_SEARCH_API_KEY = os.environ.get("BRAVE_SEARCH_API_KEY", "")
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")
OPENAI_MODEL = os.environ.get("OPENAI_MODEL", "")
AI_MODEL_PROVIDER = os.environ.get("AI_MODEL_PROVIDER", "openai")
if AI_MODEL_PROVIDER not in {"openai", "lmstudio", "relay", "groq"}:
    raise ImproperlyConfigured("AI_MODEL_PROVIDER must be openai, lmstudio, relay or groq.")
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")
GROQ_MODEL = os.environ.get("GROQ_MODEL", "").strip()
RELAY_BASE_URL = os.environ.get("RELAY_BASE_URL", "https://code.anyxml.com/v1")
RELAY_API_KEY = os.environ.get("RELAY_API_KEY", "")
RELAY_MODEL = os.environ.get("RELAY_MODEL", "claude-sonnet-5")
# Bump after changing the key's group or routing configuration in the relay console.
RELAY_CONFIG_REVISION = os.environ.get("RELAY_CONFIG_REVISION", "1")
LM_STUDIO_BASE_URL = os.environ.get("LM_STUDIO_BASE_URL", "http://127.0.0.1:1234/v1")
LM_STUDIO_MODEL = os.environ.get("LM_STUDIO_MODEL", "")
LM_STUDIO_API_KEY = os.environ.get("LM_STUDIO_API_KEY", "")
# Bump after changing model weights or LM Studio's saved inference defaults.
LM_STUDIO_CONFIG_REVISION = os.environ.get("LM_STUDIO_CONFIG_REVISION", "1")


def bounded_integer(name, default, maximum):
    try:
        value = int(os.environ.get(name, default))
        if not 0 <= value <= maximum:
            raise ValueError
        return value
    except ValueError:
        raise ImproperlyConfigured(f"{name} must be an integer from 0 to {maximum}.") from None


AI_USER_DAILY_LIMIT = bounded_integer("AI_USER_DAILY_LIMIT", "100", 100)
AI_GLOBAL_DAILY_LIMIT = bounded_integer("AI_GLOBAL_DAILY_LIMIT", "50", 1000)
AI_MAX_OUTPUT_TOKENS = max(256, bounded_integer("AI_MAX_OUTPUT_TOKENS", "1200", 4096))
LM_STUDIO_TIMEOUT_SECONDS = max(1, bounded_integer("LM_STUDIO_TIMEOUT_SECONDS", "60", 180))
RELAY_TIMEOUT_SECONDS = max(1, bounded_integer("RELAY_TIMEOUT_SECONDS", "60", 180))
GROQ_TIMEOUT_SECONDS = max(1, bounded_integer("GROQ_TIMEOUT_SECONDS", "60", 180))
# Enable only with a Brave plan explicitly permitting storage of search results.
AI_WEB_CACHE_SECONDS = bounded_integer("AI_WEB_CACHE_SECONDS", "0", 3600)
LOGGING["loggers"]["assistance"] = {"handlers": ["console"], "level": "INFO", "propagate": False}
