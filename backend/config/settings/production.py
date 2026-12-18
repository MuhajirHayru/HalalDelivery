from .base import *

import dj_database_url
from django.core.exceptions import ImproperlyConfigured

DEBUG = False
# The hosting platform hands out *.onrender.com addresses, so a service works
# even before ALLOWED_HOSTS is set there.
ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='.onrender.com,localhost,127.0.0.1', cast=Csv())

# Production database — use DATABASE_URL env var
if not HAS_GEODJANGO:
    raise ImproperlyConfigured('GeoDjango system libraries are required in production.')

DATABASES['default'] = dj_database_url.parse(config('DATABASE_URL'), conn_max_age=600)
DATABASES['default']['ENGINE'] = 'django.contrib.gis.db.backends.postgis'
DATABASES['default']['OPTIONS'] = {'connect_timeout': 10}

# Security
SECURE_SSL_REDIRECT = True
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True

# Email
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'

# CORS - restrictive in production. The hosted panel is allowed by default;
# set CORS_ALLOWED_ORIGINS / CSRF_TRUSTED_ORIGINS to allow other addresses.
CORS_ALLOW_ALL_ORIGINS = False
CORS_ALLOWED_ORIGINS = config('CORS_ALLOWED_ORIGINS', default='https://halaldelivery-web.onrender.com', cast=Csv())
CSRF_TRUSTED_ORIGINS = config('CSRF_TRUSTED_ORIGINS', default='https://halaldelivery-web.onrender.com', cast=Csv())

# Logging — more aggressive in production
LOGGING['root']['level'] = 'WARNING'
LOGGING['loggers']['django']['level'] = 'WARNING'
