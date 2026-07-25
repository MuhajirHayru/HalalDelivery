
import os

BASE_DIR = r"C:\Users\pc\Desktop\HalalDelivery\backend\apps"

apps = [
    "users", "authentication", "locations", "restaurants",
    "menu", "orders", "riders", "delivery", "payments",
    "wallets", "reviews", "coupons", "referrals", "loyalty",
    "notifications", "chat", "cms", "content", "analytics",
    "settings", "sessions", "support", "audit"
]

migration_template = '''from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion
from django.contrib.gis.db import models as gis_models


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        ('auth', '0012_alter_user_first_name_max_length'),
    ]

    operations = [
    ]
'''

for app in apps:
    app_dir = os.path.join(BASE_DIR, app)
    migrations_dir = os.path.join(app_dir, "migrations")
    
    os.makedirs(migrations_dir, exist_ok=True)
    
    init_path = os.path.join(migrations_dir, "__init__.py")
    if not os.path.exists(init_path):
        open(init_path, "w").close()
    
    out_path = os.path.join(migrations_dir, "0001_initial.py")
    with open(out_path, "w") as f:
        f.write(migration_template)

print(f"Created empty initial migrations for {len(apps)} apps")
