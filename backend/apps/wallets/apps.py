from django.apps import AppConfig


class WalletsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.wallets'
    verbose_name = 'Wallets'

    def ready(self):
        try:
            import apps.wallets.signals
        except ImportError:
            pass
