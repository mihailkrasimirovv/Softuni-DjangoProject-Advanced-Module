"""
Настройки на проекта TrailMates.

Всички чувствителни стойности се четат от променливи на средата
(файл .env в главната папка – виж .env.example).
"""

import os
import sys
from pathlib import Path

from celery.schedules import crontab
from django.core.management.utils import get_random_secret_key
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

# Зарежда променливите от файла .env (ако съществува)
load_dotenv(BASE_DIR / '.env')


# --- Сигурност -------------------------------------------------------------

DEBUG = os.environ.get('DEBUG', 'True') == 'True'

# Ако няма SECRET_KEY в средата, се генерира случаен ключ (удобно за локална работа).
SECRET_KEY = os.environ.get('SECRET_KEY') or get_random_secret_key()

ALLOWED_HOSTS = os.environ.get('ALLOWED_HOSTS', 'localhost,127.0.0.1').split(',')

# Нужно е само когато сайтът е качен в интернет (напр. https://my-app.onrender.com)
CSRF_TRUSTED_ORIGINS = []
if os.environ.get('CSRF_TRUSTED_ORIGINS'):
    CSRF_TRUSTED_ORIGINS = os.environ.get('CSRF_TRUSTED_ORIGINS').split(',')

# Render задава автоматично адреса на сайта в тази променлива
RENDER_EXTERNAL_HOSTNAME = os.environ.get('RENDER_EXTERNAL_HOSTNAME')
if RENDER_EXTERNAL_HOSTNAME:
    ALLOWED_HOSTS.append(RENDER_EXTERNAL_HOSTNAME)
    CSRF_TRUSTED_ORIGINS.append(f'https://{RENDER_EXTERNAL_HOSTNAME}')

# Включва се само когато сайтът е качен зад HTTPS (USE_HTTPS=True)
USE_HTTPS = os.environ.get('USE_HTTPS', 'False') == 'True'
if USE_HTTPS:
    # платформата приема HTTPS заявките и ги предава на приложението по HTTP
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 60 * 60 * 24 * 30  # 30 дни
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True


# --- Приложения ------------------------------------------------------------

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    'rest_framework',

    'common',
    'accounts',
    'trails',
    'hikes',
    'reviews',
    'api',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'trailmates.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'trailmates.wsgi.application'


# --- База данни ------------------------------------------------------------
# Ако е зададено DB_NAME, се използва PostgreSQL. Иначе – SQLite (без настройки).

if os.environ.get('DB_NAME'):
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': os.environ.get('DB_NAME'),
            'USER': os.environ.get('DB_USER', 'postgres'),
            'PASSWORD': os.environ.get('DB_PASSWORD', ''),
            'HOST': os.environ.get('DB_HOST', 'localhost'),
            'PORT': os.environ.get('DB_PORT', '5432'),
        }
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# --- Потребители -----------------------------------------------------------

AUTH_USER_MODEL = 'accounts.AppUser'

LOGIN_URL = 'login'
LOGIN_REDIRECT_URL = 'dashboard'
LOGOUT_REDIRECT_URL = 'home'

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]


# --- Език и време ----------------------------------------------------------

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Europe/Sofia'
USE_I18N = True
USE_TZ = True


# --- Статични и качени файлове ---------------------------------------------

STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATIC_ROOT.mkdir(exist_ok=True)  # WhiteNoise очаква папката да съществува
# WhiteNoise сервира статичните файлове и без collectstatic
WHITENOISE_USE_FINDERS = True

MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'


# --- Имейл -----------------------------------------------------------------
# По подразбиране писмата се отпечатват в конзолата.

MAILERS = {
    'default': {
        'BACKEND': os.environ.get(
            'EMAIL_BACKEND', 'django.core.mail.backends.console.EmailBackend'
        ),
    },
}
DEFAULT_FROM_EMAIL = os.environ.get('DEFAULT_FROM_EMAIL', 'noreply@trailmates.local')


# --- Django REST Framework -------------------------------------------------

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.SessionAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticatedOrReadOnly',
    ],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 10,
}


# --- Celery (асинхронни задачи) --------------------------------------------
# Ако няма CELERY_BROKER_URL (няма Redis), задачите се изпълняват веднага,
# в същия процес, за да работи проектът без допълнителни настройки.

CELERY_BROKER_URL = os.environ.get('CELERY_BROKER_URL') or None

if CELERY_BROKER_URL is None or 'test' in sys.argv:
    CELERY_TASK_ALWAYS_EAGER = True
CELERY_TIMEZONE = TIME_ZONE

# Периодична задача: всеки ден в 18:00 се пращат напомняния за утрешните преходи
CELERY_BEAT_SCHEDULE = {
    'send-hike-reminders': {
        'task': 'hikes.tasks.send_hike_reminders',
        'schedule': crontab(hour=18, minute=0),
    },
}
