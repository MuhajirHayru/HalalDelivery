import os, django
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings.base'
django.setup()
from django.db import connection
cursor = connection.cursor()
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
tables = [r[0] for r in cursor.fetchall()]
for t in tables:
    if 'account' in t or 'user' in t:
        print(t)
print(f"\nTotal tables: {len(tables)}")
