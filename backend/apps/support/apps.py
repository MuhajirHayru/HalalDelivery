from django.apps import AppConfig


class SupportConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.support'
    verbose_name = 'Support'

    def ready(self):
        try:
            import apps.support.signals
        except ImportError:
            pass
