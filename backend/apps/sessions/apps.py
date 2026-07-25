from django.apps import AppConfig


class SessionsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.sessions'
    label = 'custom_sessions'
    verbose_name = 'Sessions'

    def ready(self):
        try:
            import apps.sessions.signals
        except ImportError:
            pass
