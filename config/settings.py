"""
Django settings for the RentEase project.

Secrets and database credentials are read from environment variables. Locally
they come from a `.env` file (see `.env.example`); on the hosting platform
(Render) they are set in the service's Environment settings. Never commit the
real `.env`.
"""

import os
import sys
import warnings
from pathlib import Path

import dj_database_url
from django.core.exceptions import ImproperlyConfigured
from dotenv import load_dotenv

from . import storage_config

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / '.env')


def env(name, default=None, required=False):
    value = os.environ.get(name, default)
    if required and not value:
        raise ImproperlyConfigured(
            f'Missing environment variable {name}. Copy .env.example to .env and fill it in.'
        )
    return value


def env_bool(name, default=False):
    return str(env(name, str(default))).strip().lower() in ('1', 'true', 'yes', 'on')


def env_list(name, default=''):
    return [item.strip() for item in env(name, default).split(',') if item.strip()]


SECRET_KEY = env('SECRET_KEY', required=True)
DEBUG = env_bool('DEBUG', False)
ALLOWED_HOSTS = env_list('ALLOWED_HOSTS', 'localhost,127.0.0.1')
# Forms posted from these origins pass Django's CSRF check. Each needs its scheme,
# e.g. https://rentease.example.com
CSRF_TRUSTED_ORIGINS = env_list('CSRF_TRUSTED_ORIGINS')

# Render sets RENDER_EXTERNAL_HOSTNAME (e.g. rentease-g5.onrender.com) on every
# deploy, so the deployment domain is always allowed without hard-coding it.
RENDER_EXTERNAL_HOSTNAME = env('RENDER_EXTERNAL_HOSTNAME')
if RENDER_EXTERNAL_HOSTNAME:
    if RENDER_EXTERNAL_HOSTNAME not in ALLOWED_HOSTS:
        ALLOWED_HOSTS.append(RENDER_EXTERNAL_HOSTNAME)
    CSRF_TRUSTED_ORIGINS.append(f'https://{RENDER_EXTERNAL_HOSTNAME}')

# HTTPS in production. The host ends HTTPS at its proxy and forwards plain HTTP
# with an X-Forwarded-Proto header. On by default on Render; set SECURE_HTTPS=True
# on any other HTTPS host. Off locally, so runserver keeps working over http://.
SECURE_HTTPS = env_bool('SECURE_HTTPS', bool(RENDER_EXTERNAL_HOSTNAME))
if SECURE_HTTPS:
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
    SECURE_SSL_REDIRECT = True       # http:// → https://
    SESSION_COOKIE_SECURE = True     # login cookie only sent over HTTPS
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 60 * 60 * 24 * 30  # browsers use HTTPS only, for 30 days
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    # The HSTS preload list only accepts whole domains you own, not a subdomain of onrender.com.
    SILENCED_SYSTEM_CHECKS = ['security.W021']


INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'accounts',
    'properties',
    'payments',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    # Serves CSS/images when DEBUG=False, so the custom error pages and the app stay styled.
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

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

WSGI_APPLICATION = 'config.wsgi.application'


# Database: PostgreSQL (Supabase). Set DATABASE_URL in .env, e.g.
# postgresql://postgres.<ref>:<password>@aws-0-<region>.pooler.supabase.com:5432/postgres
DATABASES = {
    'default': dj_database_url.parse(
        env('DATABASE_URL', required=True),
        conn_max_age=60,
        conn_health_checks=True,
    )
}

# Drops the test database WITH (FORCE) so Supabase's pooler can't block it (ISS-02).
TEST_RUNNER = 'config.test_runner.SupabaseTestRunner'


# Authentication
AUTH_USER_MODEL = 'accounts.User'
AUTHENTICATION_BACKENDS = ['accounts.backends.EmailOrUsernameBackend']
LOGIN_URL = 'accounts:login'
LOGIN_REDIRECT_URL = 'accounts:dashboard'
LOGOUT_REDIRECT_URL = 'accounts:login'

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]


LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Asia/Manila'
USE_I18N = True
USE_TZ = True


STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
# `collectstatic` copies (and compresses) every static file here. The deploy build runs it,
# and WhiteNoise serves the result through gunicorn, so no separate web server is needed.
STATIC_ROOT = BASE_DIR / 'staticfiles'
# Locally (DEBUG, or before collectstatic has run) WhiteNoise serves straight from static/,
# so `collectstatic` isn't needed to run the app on your own computer.
WHITENOISE_USE_FINDERS = DEBUG or not STATIC_ROOT.is_dir()
# ...and don't warn that the (unused) collectstatic folder is missing.
warnings.filterwarnings('ignore', message='No directory at', category=UserWarning)

# Uploaded files: profile photos, GCash QR codes, and payment receipts.
# With SUPABASE_S3_* in .env they go to a private Supabase Storage bucket (ISS-01);
# otherwise to the local media/ folder. See config/storage_config.py.
MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Tests never touch the real bucket: uploads are kept in memory instead.
TESTING = len(sys.argv) > 1 and sys.argv[1] == 'test'
STORAGES = {
    'default': ({'BACKEND': 'django.core.files.storage.InMemoryStorage'} if TESTING
                else storage_config.default_storage(env)),
    # collectstatic also writes gzip copies, which WhiteNoise sends to browsers that accept them.
    'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage' if TESTING
                    else 'whitenoise.storage.CompressedStaticFilesStorage'},
}

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Print server errors (with tracebacks) and warnings to the console, so they appear in the
# hosting platform's logs. By default Django only emails them to ADMINS when DEBUG=False.
# Users still only see the custom error pages. Skipped in tests to keep their output clean.
if not TESTING:
    LOGGING = {
        'version': 1,
        'disable_existing_loggers': False,
        'handlers': {'console': {'class': 'logging.StreamHandler'}},
        'root': {'handlers': ['console'], 'level': 'WARNING'},
        'loggers': {
            'django': {'handlers': ['console'], 'level': env('DJANGO_LOG_LEVEL', 'WARNING'), 'propagate': False},
        },
    }
