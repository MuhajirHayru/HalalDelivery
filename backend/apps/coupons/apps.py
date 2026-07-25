from django.apps import AppConfig


class CouponsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.coupons'
    verbose_name = 'Coupons'

    def ready(self):
        try:
            import apps.coupons.signals
        except ImportError:
            pass
