from django.apps import AppConfig


class LocationsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.locations'
    verbose_name = 'Locations'

    def ready(self):
        try:
            import apps.locations.signals
        except ImportError:
            pass
