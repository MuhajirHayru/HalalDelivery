from decouple import config

from .base import *

ENVIRONMENT = config('DJANGO_ENVIRONMENT', default='local')

if ENVIRONMENT == 'production':
    from .production import *
elif ENVIRONMENT == 'staging':
    from .staging import *
else:
    from .local import *
