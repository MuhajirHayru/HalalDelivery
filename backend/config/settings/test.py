from .local import *

LOGGING['root']['level'] = 'WARNING'
LOGGING['loggers']['django']['level'] = 'WARNING'
LOGGING.setdefault('loggers', {})['django.db.backends'] = {'handlers': [], 'level': 'WARNING', 'propagate': False}
