import os
import re

def extract_models(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Simple extraction of class definitions
    lines = content.split('\n')
    models = []
    current_model = []
    in_class = False
    indent_level = 0

    for line in lines:
        stripped = line.lstrip()
        if stripped.startswith('class ') and '(models.' in stripped:
            if current_model:
                models.append('\n'.join(current_model))
            current_model = [line]
            in_class = True
            indent_level = len(line) - len(stripped)
        elif in_class:
            if stripped and not stripped.startswith('#'):
                cur_indent = len(line) - len(stripped)
                if cur_indent <= indent_level and not stripped.startswith('@'):
                    current_model.append(line)
                    in_class = False
                else:
                    current_model.append(line)

    if current_model:
        models.append('\n'.join(current_model))

    return '\n'.join(models)


def create_migration(app_name, models_text, app_dir):
    migration_content = f'''from django.db import migrations, models
import django.db.models.deletion
import django.contrib.gis.db.models as gis_models


class Migration(migrations.Migration):
    initial = True
    dependencies = []

    operations = [
{migrations_content}
    ]
'''
    return migration_content


BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
apps_dir = os.path.join(BACKEND_DIR, 'apps')

for app_name in os.listdir(apps_dir):
    app_path = os.path.join(apps_dir, app_name)
    if not os.path.isdir(app_path):
        continue

    models_file = os.path.join(app_path, 'models.py')
    if not os.path.exists(models_file):
        continue

    migrations_dir = os.path.join(app_path, 'migrations')
    if not os.path.exists(migrations_dir):
        os.makedirs(migrations_dir)

    with open(os.path.join(migrations_dir, '__init__.py'), 'w') as f:
        f.write('')

    print(f'Created migration for: {app_name}')

print('Done!')