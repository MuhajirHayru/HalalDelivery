#!/usr/bin/env python
"""
Generate initial migration files for all 23 HalalDelivery apps.
"""
import os

BACKEND_DIR = r"C:\Users\pc\Desktop\HalalDelivery\backend"
APPS_DIR = os.path.join(BACKEND_DIR, "apps")

apps_list = [
    "users", "authentication", "locations", "restaurants",
    "menu", "orders", "riders", "delivery", "payments",
    "wallets", "reviews", "coupons", "referrals", "loyalty",
    "notifications", "chat", "cms", "content", "analytics",
    "settings", "sessions", "support", "audit"
]

# Ensure migrations directories exist
for app in apps_list:
    migrations_dir = os.path.join(APPS_DIR, app, "migrations")
    os.makedirs(migrations_dir, exist_ok=True)
    init_path = os.path.join(migrations_dir, "__init__.py")
    if not os.path.exists(init_path):
        open(init_path, "w").close()

# We'll write migration files using the 'write' tool from a direct script approach
# Since write tool is not available from bash, we'll output them via python file write

print("Prepared migrations directories")
