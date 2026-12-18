"""
Django settings for HalalDelivery platform.
"""
import os
from datetime import timedelta
from pathlib import Path
from decouple import config, Csv

BASE_DIR = Path(__file__).resolve().parent.parent.parent

SECRET_KEY = config('SECRET_KEY', default='dev-secret-key-change-in-production')

DEBUG = config('DEBUG', default=True, cast=bool)

if 'GDAL_LIBRARY_PATH' not in os.environ:
    candidate = BASE_DIR / 'gdal' / 'gdal.dll'
    if candidate.exists():
        os.environ['GDAL_LIBRARY_PATH'] = str(candidate)

GDAL_LIBRARY_PATH = os.environ.get('GDAL_LIBRARY_PATH', '')

ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='*', cast=Csv())

# Application definition
DJANGO_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.sites',
    'django.contrib.sitemaps',
]

try:
    from django.contrib.gis.geos import Point  # noqa
    DJANGO_APPS.append('django.contrib.gis')
    HAS_GEODJANGO = True
except Exception:
    HAS_GEODJANGO = False

THIRD_PARTY_APPS = [
    'rest_framework',
    'rest_framework_simplejwt',
    'rest_framework_simplejwt.token_blacklist',
    'corsheaders',
    'django_filters',
    'channels',
    'drf_spectacular',
    'drf_spectacular_sidecar',
    'django_countries',
    'phonenumber_field',
    'import_export',
    'auditlog',
    'constance',
    'storages',
    'allauth',
    'allauth.account',
    'allauth.socialaccount',
    'allauth.socialaccount.providers.google',
    'allauth.socialaccount.providers.facebook',
    'allauth.socialaccount.providers.apple',
    'debug_toolbar',
]

LOCAL_APPS = [
    'apps.accounts',
    'apps.locations',
    'apps.restaurants',
    'apps.menu',
    'apps.orders',
    'apps.delivery',
    'apps.payments',
    'apps.reviews',
    'apps.coupons',
    'apps.wallets',
    'apps.notifications',
    'apps.chat',
    'apps.analytics',
    'apps.cms',
    'apps.support',
]

INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'debug_toolbar.middleware.DebugToolbarMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.locale.LocaleMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'auditlog.middleware.AuditlogMiddleware',
    'allauth.account.middleware.AccountMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'django.template.context_processors.i18n',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'
ASGI_APPLICATION = 'config.asgi.application'

# Database
DB_ENGINE = config('DATABASE_ENGINE', default='django.db.backends.sqlite3')
if DB_ENGINE == 'django.db.backends.sqlite3':
    DATABASES = {
        'default': {
            'ENGINE': DB_ENGINE,
            'NAME': BASE_DIR / config('DATABASE_NAME', default='db.sqlite3'),
        }
    }
elif HAS_GEODJANGO:
    DATABASES = {
        'default': {
            'ENGINE': 'django.contrib.gis.db.backends.postgis',
            'NAME': config('DATABASE_NAME', default='halaldelivery'),
            'USER': config('DATABASE_USER', default='postgres'),
            'PASSWORD': config('DATABASE_PASSWORD', default='postgres'),
            'HOST': config('DATABASE_HOST', default='localhost'),
            'PORT': config('DATABASE_PORT', default='5432'),
            'CONN_MAX_AGE': 600,
            'OPTIONS': {
                'connect_timeout': 10,
            },
        }
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': DB_ENGINE,
            'NAME': config('DATABASE_NAME', default='halaldelivery'),
            'USER': config('DATABASE_USER', default='postgres'),
            'PASSWORD': config('DATABASE_PASSWORD', default='postgres'),
            'HOST': config('DATABASE_HOST', default='localhost'),
            'PORT': config('DATABASE_PORT', default='5432'),
            'CONN_MAX_AGE': 600,
            'OPTIONS': {
                'connect_timeout': 10,
            },
        }
    }

# Cache
try:
    import redis as _redis_test
    _conn = _redis_test.Redis.from_url(config('REDIS_URL', default='redis://127.0.0.1:6379/1'), socket_connect_timeout=1)
    _conn.ping()
    _conn.close()
    CACHES = {
        'default': {
            'BACKEND': 'django_redis.cache.RedisCache',
            'LOCATION': config('REDIS_URL', default='redis://127.0.0.1:6379/1'),
            'OPTIONS': {
                'CLIENT_CLASS': 'django_redis.client.DefaultClient',
                'COMPRESSOR': 'django_redis.compressors.zlib.ZlibCompressor',
            },
            'KEY_PREFIX': 'halal',
            'TIMEOUT': 300,
        }
    }
except Exception:
    CACHES = {
        'default': {
            'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
        }
    }

# Celery
CELERY_BROKER_URL = config('CELERY_BROKER_URL', default='redis://127.0.0.1:6379/0')
CELERY_RESULT_BACKEND = 'django-db'
CELERY_CACHE_BACKEND = 'django-cache'
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'
CELERY_TIMEZONE = 'UTC'
CELERY_TASK_TRACK_STARTED = True
CELERY_TASK_TIME_LIMIT = 30 * 60
CELERY_BEAT_SCHEDULER = 'django_celery_beat.schedulers:DatabaseScheduler'

# Channels
def _redis_reachable(url):
    try:
        import redis
        client = redis.Redis.from_url(url, socket_connect_timeout=1)
        client.ping()
        client.close()
        return True
    except Exception:
        return False


# Redis is used for the channel layer only when it is actually running (same
# idea as the cache above). Otherwise the in-process layer is used, so
# WebSocket broadcasts never wait on connection timeouts when Redis is absent.
CHANNEL_REDIS_URL = config('REDIS_URL', default='redis://127.0.0.1:6379/2')
try:
    import channels_redis  # noqa: F401
    _CHANNEL_REDIS_AVAILABLE = _redis_reachable(CHANNEL_REDIS_URL)
except ImportError:
    _CHANNEL_REDIS_AVAILABLE = False

if _CHANNEL_REDIS_AVAILABLE:
    CHANNEL_LAYERS = {
        'default': {
            'BACKEND': 'channels_redis.core.RedisChannelLayer',
            'CONFIG': {
                'hosts': [CHANNEL_REDIS_URL],
            },
        },
    }
else:
    CHANNEL_LAYERS = {
        'default': {
            'BACKEND': 'channels.layers.InMemoryChannelLayer',
        },
    }

# Authentication
AUTH_USER_MODEL = 'accounts.User'

AUTHENTICATION_BACKENDS = [
    'django.contrib.auth.backends.ModelBackend',
    'allauth.account.auth_backends.AuthenticationBackend',
]

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# REST Framework
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        # SimpleJWT authentication that also rejects not-yet-approved accounts.
        'apps.accounts.authentication.ActiveUserJWTAuthentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.IsAuthenticated',
    ),
    'DEFAULT_RENDERER_CLASSES': (
        'rest_framework.renderers.JSONRenderer',
    ),
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20,
    'DEFAULT_FILTER_BACKENDS': [
        'django_filters.rest_framework.DjangoFilterBackend',
        'rest_framework.filters.SearchFilter',
        'rest_framework.filters.OrderingFilter',
    ],
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle',
        'rest_framework.throttling.ScopedRateThrottle',
    ],
    'DEFAULT_THROTTLE_RATES': {
        'anon': '100/hour',
        'user': '1000/hour',
        'login': '5/minute',
        'otp': '3/minute',
        'order': '30/minute',
    },
    'EXCEPTION_HANDLER': 'core.exceptions.custom_exception_handler',
    'DEFAULT_SCHEMA_CLASS': 'drf_spectacular.openapi.AutoSchema',
}

# JWT
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=30),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
    'UPDATE_LAST_LOGIN': True,
    'ALGORITHM': 'HS256',
    'SIGNING_KEY': SECRET_KEY,
    'AUTH_HEADER_TYPES': ('Bearer',),
    'AUTH_TOKEN_CLASSES': ('rest_framework_simplejwt.tokens.AccessToken',),
    'TOKEN_TYPE_CLAIM': 'token_type',
}

# DRF Spectacular
SPECTACULAR_SETTINGS = {
    'TITLE': 'HalalDelivery API',
    'DESCRIPTION': 'International Halal Food Delivery Platform',
    'VERSION': '1.0.0',
    'SERVE_INCLUDE_SCHEMA': False,
    'COMPONENT_SPLIT_REQUEST': True,
    'SWAGGER_UI_DIST': 'SIDECAR',
    'SWAGGER_UI_FAVICON_HREF': 'SIDECAR',
    'REDOC_DIST': 'SIDECAR',
}

# Internationalization
LANGUAGE_CODE = 'en'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

LANGUAGES = [
    ('en', 'English'),
    ('ar', 'Arabic'),
    ('fr', 'French'),
    ('am', 'Amharic'),
    ('tr', 'Turkish'),
    ('so', 'Somali'),
]

LOCALE_PATHS = [BASE_DIR / 'locale']

# Static & Media
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# File uploads
FILE_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024  # 10MB
DATA_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024

# Cloudinary / S3
CLOUDINARY_STORAGE = {
    'CLOUD_NAME': config('CLOUDINARY_CLOUD_NAME', default=''),
    'API_KEY': config('CLOUDINARY_API_KEY', default=''),
    'API_SECRET': config('CLOUDINARY_API_SECRET', default=''),
}

# AWS S3
AWS_ACCESS_KEY_ID = config('AWS_ACCESS_KEY_ID', default='')
AWS_SECRET_ACCESS_KEY = config('AWS_SECRET_ACCESS_KEY', default='')
AWS_STORAGE_BUCKET_NAME = config('AWS_STORAGE_BUCKET_NAME', default='')
AWS_S3_REGION_NAME = config('AWS_S3_REGION_NAME', default='us-east-1')
AWS_S3_CUSTOM_DOMAIN = f'{AWS_STORAGE_BUCKET_NAME}.s3.amazonaws.com'

if config('USE_S3', default=False, cast=bool):
    DEFAULT_FILE_STORAGE = 'storages.backends.s3boto3.S3Boto3Storage'
    STATICFILES_STORAGE = 'storages.backends.s3boto3.S3StaticStorage'
elif config('USE_CLOUDINARY', default=False, cast=bool):
    DEFAULT_FILE_STORAGE = 'cloudinary_storage.storage.MediaCloudinaryStorage'

# CORS
CORS_ALLOW_ALL_ORIGINS = DEBUG
CORS_ALLOWED_ORIGINS = config('CORS_ALLOWED_ORIGINS', default='http://localhost:5173', cast=Csv())
CORS_ALLOW_CREDENTIALS = True

# CSRF
CSRF_TRUSTED_ORIGINS = config('CSRF_TRUSTED_ORIGINS', default='http://localhost:5173', cast=Csv())

# Site
SITE_ID = 1
SITE_NAME = 'HalalDelivery'
SITE_DOMAIN = config('SITE_DOMAIN', default='localhost:8000')

# Email
EMAIL_BACKEND = config('EMAIL_BACKEND', default='django.core.mail.backends.console.EmailBackend')
EMAIL_HOST = config('EMAIL_HOST', default='smtp.gmail.com')
EMAIL_PORT = config('EMAIL_PORT', default=587, cast=int)
EMAIL_USE_TLS = config('EMAIL_USE_TLS', default=True, cast=bool)
EMAIL_HOST_USER = config('EMAIL_HOST_USER', default='')
EMAIL_HOST_PASSWORD = config('EMAIL_HOST_PASSWORD', default='')
DEFAULT_FROM_EMAIL = config('DEFAULT_FROM_EMAIL', default='noreply@halaldelivery.com')

# Firebase
FIREBASE_CREDENTIALS = config('FIREBASE_CREDENTIALS', default='')

# Stripe
STRIPE_PUBLIC_KEY = config('STRIPE_PUBLIC_KEY', default='')
STRIPE_SECRET_KEY = config('STRIPE_SECRET_KEY', default='')
STRIPE_WEBHOOK_SECRET = config('STRIPE_WEBHOOK_SECRET', default='')

# PayPal
PAYPAL_CLIENT_ID = config('PAYPAL_CLIENT_ID', default='')
PAYPAL_CLIENT_SECRET = config('PAYPAL_CLIENT_SECRET', default='')
PAYPAL_MODE = config('PAYPAL_MODE', default='sandbox')

# Chapa
CHAPA_SECRET_KEY = config('CHAPA_SECRET_KEY', default='')
CHAPA_PUBLIC_KEY = config('CHAPA_PUBLIC_KEY', default='')
CHAPA_BASE_URL = config('CHAPA_BASE_URL', default='https://api.chapa.co/v1')
CHAPA_WEBHOOK_SECRET = config('CHAPA_WEBHOOK_SECRET', default='')
CHAPA_RETURN_URL = config('CHAPA_RETURN_URL', default='http://localhost:5173/payment-callback')
CHAPA_CALLBACK_URL = config('CHAPA_CALLBACK_URL', default='http://localhost:8000/api/v1/payments/webhook/chapa/')
CHAPA_PAYMENT_EMAIL = config('CHAPA_PAYMENT_EMAIL', default='payments@halal.com')

# Maps
GOOGLE_MAPS_API_KEY = config('GOOGLE_MAPS_API_KEY', default='')

# Gebeta Maps (Ethiopia-focused maps, geocoding and routing)
# The key is only ever used server-side. GEBETA_API_KEY is accepted as an alias.
GEBETA_MAPS_API_KEY = config('GEBETA_MAPS_API_KEY', default=config('GEBETA_API_KEY', default=''))
GEBETA_MAPS_BASE_URL = config('GEBETA_MAPS_BASE_URL', default='https://mapapi.gebeta.app')
GEBETA_TILES_BASE_URL = config('GEBETA_TILES_BASE_URL', default='https://tiles.gebeta.app')
GEBETA_TILE_STYLE = config('GEBETA_TILE_STYLE', default='raster')
GEBETA_MAPS_TIMEOUT = config('GEBETA_MAPS_TIMEOUT', default=8, cast=int)
# When no Gebeta key is configured the tile proxy falls back to this raster source.
MAP_TILE_FALLBACK_URL = config(
    'MAP_TILE_FALLBACK_URL',
    default='https://tile.openstreetmap.org/{z}/{x}/{y}.png',
)

# GeoIP
GEOIP_PATH = BASE_DIR / 'geoip'

# Security
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = 'DENY'
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG
SECURE_HSTS_SECONDS = 31536000 if not DEBUG else 0
SECURE_HSTS_INCLUDE_SUBDOMAINS = not DEBUG
SECURE_HSTS_PRELOAD = not DEBUG

# CSP
CSP_DEFAULT_SRC = ("'self'",)
CSP_STYLE_SRC = ("'self'", "'unsafe-inline'", 'fonts.googleapis.com', 'cdn.jsdelivr.net')
CSP_SCRIPT_SRC = ("'self'", "'unsafe-inline'", "'unsafe-eval'", 'maps.googleapis.com')
CSP_FONT_SRC = ("'self'", 'fonts.gstatic.com', 'cdn.jsdelivr.net')
CSP_IMG_SRC = (
    "'self'",
    'data:',
    'blob:',
    '*.cloudinary.com',
    '*.s3.amazonaws.com',
    'maps.googleapis.com',
    'tiles.gebeta.app',
)
CSP_CONNECT_SRC = ("'self'", 'wss:', 'ws:', 'api.chapa.co', 'mapapi.gebeta.app', 'tiles.gebeta.app')
CSP_FRAME_SRC = ("'self'", 'js.stripe.com', 'www.paypal.com', 'checkout.chapa.co')
CSP_WORKER_SRC = ("'self'", 'blob:')

# Rate limiting
RATELIMIT_ENABLE = True
RATELIMIT_USE_CACHE = 'default'

# Default primary key
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Constance
CONSTANCE_CONFIG = {
    'MAX_DELIVERY_RADIUS_KM': (30, 'Maximum delivery radius in kilometers'),
    'RIDER_SEARCH_RADIUS_KM': (10, 'Initial rider search radius'),
    'RIDER_ASSIGNMENT_TIMEOUT': (60, 'Seconds before rider request times out'),
    'DELIVERY_FEE_BASE': (5.00, 'Base delivery fee'),
    'DELIVERY_FEE_PER_KM': (1.50, 'Additional delivery fee per kilometer'),
    'SERVICE_FEE_PERCENTAGE': (10, 'Platform service fee percentage'),
    'MINIMUM_ORDER_AMOUNT': (10.00, 'Minimum order amount'),
    'MAX_COUPON_DISCOUNT': (50, 'Maximum coupon discount percentage'),
    'LOYALTY_POINTS_PER_ORDER': (10, 'Loyalty points earned per order'),
    'LOYALTY_POINT_VALUE': (0.01, 'Monetary value of one loyalty point'),
    'REFERRAL_BONUS_CUSTOMER': (5.00, 'Referral bonus for customer'),
    'REFERRAL_BONUS_REFERRED': (5.00, 'Referral bonus for referred user'),
    'PLATFORM_CURRENCY': ('ETB', 'Platform default currency'),
    'TAX_PERCENTAGE': (8, 'Default tax percentage'),
    'CHAPA_ENABLED': ('True', 'Enable Chapa payments'),
    'CASH_ON_DELIVERY_ENABLED': ('True', 'Enable cash on delivery'),
    'WALLET_TOPUP_ENABLED': ('True', 'Enable wallet top-up via Chapa'),
    'AUTO_APPROVE_RESTAURANTS': ('False', 'Auto-approve new restaurants'),
    'AUTO_VERIFY_RIDERS': ('False', 'Auto-verify new riders'),
    'FREE_DELIVERY_THRESHOLD': (50.00, 'Minimum order amount for free delivery'),
    'EXPRESS_DELIVERY_FEE': (3.99, 'Express delivery surcharge'),
    'PLATFORM_NAME': ('HalalDelivery', 'Platform display name'),
    'PLATFORM_TAGLINE': ('Premium Halal Food Delivery', 'Platform tagline'),
    'DEFAULT_MAP_LAT': (9.0054, 'Default map center latitude'),
    'DEFAULT_MAP_LNG': (38.7636, 'Default map center longitude'),
    'QUICK_TOPUP_AMOUNTS': ('50,100,200,500', 'Comma-separated quick top-up amounts'),
    'SUPPORTED_LANGUAGES': ('en,ar,fr', 'Comma-separated supported language codes'),
    'STANDARD_DELIVERY_MINUTES': (30, 'Standard delivery minimum minutes'),
    'STANDARD_DELIVERY_MAX_MINUTES': (45, 'Standard delivery maximum minutes'),
    'EXPRESS_DELIVERY_MINUTES': (15, 'Express delivery minimum minutes'),
    'EXPRESS_DELIVERY_MAX_MINUTES': (20, 'Express delivery maximum minutes'),
    'CUISINE_TYPES': ('Ethiopian,Middle Eastern,South Asian,Turkish,Indonesian,Moroccan,American,Chinese,Japanese,Korean,Thai,Mediterranean', 'Comma-separated cuisine type options'),
    'ORDER_STATUS_LABELS': ('PENDING:Pending,CONFIRMED:Confirmed,PREPARING:Preparing,READY_FOR_PICKUP:Ready,ASSIGNED:Assigned,PICKED_UP:Picked Up,ON_THE_WAY:On the Way,DELIVERED:Delivered,CANCELLED:Cancelled', 'Comma-separated status:label pairs'),
}

CONSTANCE_CONFIG_FIELDSETS = {
    'Delivery Settings': ('MAX_DELIVERY_RADIUS_KM', 'RIDER_SEARCH_RADIUS_KM', 'RIDER_ASSIGNMENT_TIMEOUT', 'STANDARD_DELIVERY_MINUTES', 'STANDARD_DELIVERY_MAX_MINUTES', 'EXPRESS_DELIVERY_MINUTES', 'EXPRESS_DELIVERY_MAX_MINUTES'),
    'Pricing': ('DELIVERY_FEE_BASE', 'DELIVERY_FEE_PER_KM', 'SERVICE_FEE_PERCENTAGE', 'MINIMUM_ORDER_AMOUNT', 'FREE_DELIVERY_THRESHOLD', 'EXPRESS_DELIVERY_FEE'),
    'Rewards': ('MAX_COUPON_DISCOUNT', 'LOYALTY_POINTS_PER_ORDER', 'LOYALTY_POINT_VALUE'),
    'Referrals': ('REFERRAL_BONUS_CUSTOMER', 'REFERRAL_BONUS_REFERRED'),
    'Payments': ('PLATFORM_CURRENCY', 'TAX_PERCENTAGE', 'CHAPA_ENABLED', 'CASH_ON_DELIVERY_ENABLED', 'WALLET_TOPUP_ENABLED', 'QUICK_TOPUP_AMOUNTS'),
    'Auto Approvals': ('AUTO_APPROVE_RESTAURANTS', 'AUTO_VERIFY_RIDERS'),
    'Platform Branding': ('PLATFORM_NAME', 'PLATFORM_TAGLINE', 'SUPPORTED_LANGUAGES', 'CUISINE_TYPES'),
    'Map Defaults': ('DEFAULT_MAP_LAT', 'DEFAULT_MAP_LNG'),
    'Order Statuses': ('ORDER_STATUS_LABELS',),
}

CONSTANCE_BACKEND = 'constance.backends.database.DatabaseBackend'

# Logging
LOG_DIR = BASE_DIR / 'logs'
LOG_DIR.mkdir(parents=True, exist_ok=True)

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
        'simple': {
            'format': '{levelname} {asctime} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'simple',
        },
        'file': {
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': LOG_DIR / 'django.log',
            'maxBytes': 10 * 1024 * 1024,
            'backupCount': 10,
            'formatter': 'verbose',
        },
        'audit_file': {
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': LOG_DIR / 'audit.log',
            'maxBytes': 10 * 1024 * 1024,
            'backupCount': 10,
            'formatter': 'verbose',
        },
    },
    'root': {
        'handlers': ['console', 'file'],
        'level': 'INFO',
    },
    'loggers': {
        'django': {
            'handlers': ['console', 'file'],
            'level': 'INFO',
            'propagate': False,
        },
        'auditlog': {
            'handlers': ['audit_file'],
            'level': 'INFO',
            'propagate': False,
        },
    },
}
