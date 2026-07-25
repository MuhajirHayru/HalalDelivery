from django.apps import AppConfig


class MenuConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.menu'
    verbose_name = 'Menu'

    def ready(self):
        try:
            import apps.menu.signals
        except ImportError:
            pass
