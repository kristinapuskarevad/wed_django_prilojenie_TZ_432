"""
Настройки Django-проекта «MathCalc Web» — веб-сервис для математических
вычислений и визуализации данных.

Значения можно переопределить переменными окружения (см. .env.example):
    DJANGO_SECRET_KEY   — секретный ключ;
    DJANGO_DEBUG        — режим отладки (True/False);
    DJANGO_ALLOWED_HOSTS— список хостов через запятую;
    TIME_ZONE           — часовой пояс.
"""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def _env_bool(name: str, default: bool) -> bool:
    value = os.environ.get(name)
    if value is None:
        return default
    return value.strip().lower() in ("1", "true", "yes", "on")


SECRET_KEY = os.environ.get(
    "DJANGO_SECRET_KEY",
    "django-insecure-dev-key-%(here)s" % {"here": "change-me-in-production"},
)

DEBUG = _env_bool("DJANGO_DEBUG", True)

ALLOWED_HOSTS = [
    host.strip()
    for host in os.environ.get("DJANGO_ALLOWED_HOSTS", "127.0.0.1,localhost").split(",")
    if host.strip()
]

# Настройки отладки разрешаем на любых хостах (удобно для локального запуска).
if DEBUG:
    ALLOWED_HOSTS += ["*"]

# ---------------------------------------------------------------------------
# Приложения
# ---------------------------------------------------------------------------

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "tasks",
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

# WhiteNoise раздаёт статические файлы в продакшене без отдельного веб-сервера.
# Подключается автоматически, только если пакет установлен (pip install whitenoise);
# для локального запуска он не обязателен.
try:
    import whitenoise.middleware  # noqa: F401

    MIDDLEWARE.insert(1, "whitenoise.middleware.WhiteNoiseMiddleware")
except ImportError:
    pass

ROOT_URLCONF = "config.urls"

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
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# ---------------------------------------------------------------------------
# База данных (SQLite — без дополнительной настройки)
# ---------------------------------------------------------------------------

# Путь можно переопределить переменной окружения DJANGO_DB_PATH — так
# start.sh при запуске в облаке размещает базу в $DATA_DIR.
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": os.environ.get("DJANGO_DB_PATH") or BASE_DIR / "db.sqlite3",
    }
}

# ---------------------------------------------------------------------------
# Работа за обратным прокси (ZCode Sites, типичный реверс-прокси)
# ---------------------------------------------------------------------------

# Реальный домен приходит в X-Forwarded-Host, схема — в X-Forwarded-Proto.
USE_X_FORWARDED_HOST = True
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

# Доверенные источники для CSRF-проверки (через запятую в переменной окружения).
CSRF_TRUSTED_ORIGINS = [
    origin for origin in os.environ.get("CSRF_TRUSTED_ORIGINS", "").split(",") if origin
]

# ---------------------------------------------------------------------------
# Валидация паролей (стандартная; проект не использует авторизацию,
# но admin-панель остаётся доступной)
# ---------------------------------------------------------------------------

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# ---------------------------------------------------------------------------
# Локализация
# ---------------------------------------------------------------------------

LANGUAGE_CODE = "ru-ru"

TIME_ZONE = os.environ.get("TIME_ZONE", "Europe/Moscow")

USE_I18N = True

USE_TZ = True

# ---------------------------------------------------------------------------
# Статические файлы
# ---------------------------------------------------------------------------

STATIC_URL = "static/"

STATICFILES_DIRS = [BASE_DIR / "static"]

# Каталог, куда collectstatic складывает файлы для продакшена (WhiteNoise).
STATIC_ROOT = BASE_DIR / "staticfiles"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
