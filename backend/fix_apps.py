#!/usr/bin/env python
"""Restore apps.py to original state then patch for optional signals."""
import os

apps_dir = r"C:\Users\pc\Desktop\HalalDelivery\backend\apps"

app_configs = {
    "users": "Users",
    "authentication": "Authentication",
    "locations": "Locations",
    "restaurants": "Restaurants",
    "menu": "Menu",
    "orders": "Orders",
    "riders": "Riders",
    "delivery": "Delivery",
    "payments": "Payments",
    "wallets": "Wallets",
    "reviews": "Reviews",
    "coupons": "Coupons",
    "referrals": "Referrals",
    "loyalty": "Loyalty",
    "notifications": "Notifications",
    "chat": "Chat",
    "cms": "Cms",
    "content": "Content",
    "analytics": "Analytics",
    "settings": "Settings",
    "sessions": "Sessions",
    "support": "Support",
    "audit": "Audit",
}

for app_name, verbose_name in app_configs.items():
    apps_py = os.path.join(apps_dir, app_name, "apps.py")
    
    content = f'''from django.apps import AppConfig


class {verbose_name}Config(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.{app_name}'
    verbose_name = '{verbose_name}'

    def ready(self):
        try:
            import apps.{app_name}.signals
        except ImportError:
            pass
'''
    with open(apps_py, "w", encoding="utf-8") as f:
        f.write(content)
    
    print(f"Patched: {app_name}/apps.py")
