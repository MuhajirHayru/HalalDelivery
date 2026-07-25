from django.apps import AppConfig


class RidersConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.riders'
    verbose_name = 'Riders'

    def ready(self):
        try:
            import apps.riders.signals
        except ImportError:
            pass
