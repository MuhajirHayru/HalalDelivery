#!/usr/bin/env python
"""
Generate initial migration files for all 23 HalalDelivery apps.
"""
import os

BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
APPS_DIR = os.path.join(BACKEND_DIR, "apps")

def write_migration(app_name, dependencies, operations):
    migrations_dir = os.path.join(APPS_DIR, app_name, "migrations")
    os.makedirs(migrations_dir, exist_ok=True)
    
    init_path = os.path.join(migrations_dir, "__init__.py")
    if not os.path.exists(init_path):
        open(init_path, "w").close()
    
    out_path = os.path.join(migrations_dir, "0001_initial.py")
    
    deps_str = ",\n        ".join([f"('{app}', '{mig}')" for app, mig in dependencies])
    
    ops_str = ",\n".join(operations)
    
    content = f'''from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion
from django.contrib.gis.db import models as gis_models


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        {deps_str}
    ]

    operations = [
{ops_str}
    ]
'''
    
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(content)
    
    print(f"Created: {app_name}/migrations/0001_initial.py")


def field_repr(name, field_type, **kwargs):
    args = []
    for k, v in kwargs.items():
        if v is None:
            args.append(f"{k}=None")
        elif v is True:
            args.append(f"{k}=True")
        elif v is False:
            args.append(f"{k}=False")
        elif isinstance(v, str):
            args.append(f'{k}="{v}"')
        else:
            args.append(f"{k}={v}")
    
    if args:
        args_str = ",\n".join(args)
        return f"            ('{name}', {field_type}(\n{args_str}\n            )),"
    else:
        return f"            ('{name}', {field_type}),"


# ============================================================================
# USERS
# ============================================================================
write_migration("users", [
    ("auth", "0012_alter_user_first_name_max_length"),
], [
    '''migrations.CreateModel(
        name='User',
        fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('password', models.CharField(max_length=128, verbose_name='password')),
            ('last_login', models.DateTimeField(blank=True, null=True, verbose_name='last login')),
            ('is_superuser', models.BooleanField(default=False, help_text='Designates that this user has all permissions without explicitly assigning them.', verbose_name='superuser status')),
            ('username', models.CharField(blank=True, max_length=150, null=True, unique=True)),
            ('email', models.EmailField(blank=True, max_length=254, null=True, unique=True)),
            ('phone', phonenumber_field.modelfields.PhoneNumberField(blank=True, max_length=128, null=True, unique=True)),
            ('role', models.CharField(choices=[('SUPER_ADMIN', 'Super Administrator'), ('ADMIN', 'System Administrator'), ('RESTAURANT_OWNER', 'Restaurant Owner'), ('RESTAURANT_STAFF', 'Restaurant Staff'), ('DELIVERY_RIDER', 'Delivery Rider'), ('CUSTOMER', 'Customer'), ('GUEST', 'Guest')], default='GUEST', max_length=20)),
            ('status', models.CharField(choices=[('ACTIVE', 'Active'), ('SUSPENDED', 'Suspended'), ('BANNED', 'Banned'), ('PENDING', 'Pending')], default='ACTIVE', max_length=20)),
            ('avatar', models.ImageField(blank=True, null=True, upload_to='avatars/')),
            ('cover', models.ImageField(blank=True, null=True, upload_to='covers/')),
            ('full_name', models.CharField(blank=True, max_length=255)),
            ('bio', models.TextField(blank=True)),
            ('date_of_birth', models.DateField(blank=True, null=True)),
            ('gender', models.CharField(blank=True, choices=[('MALE', 'Male'), ('FEMALE', 'Female'), ('OTHER', 'Other')], max_length=10)),
            ('language', models.CharField(default='en', max_length=10)),
            ('currency', models.CharField(default='USD', max_length=10)),
            ('timezone', models.CharField(default='UTC', max_length=50)),
            ('is_verified', models.BooleanField(default=False)),
            ('email_verified', models.BooleanField(default=False)),
            ('phone_verified', models.BooleanField(default=False)),
            ('two_factor_enabled', models.BooleanField(default=False)),
            ('two_factor_secret', models.CharField(blank=True, max_length=255)),
            ('firebase_token', models.CharField(blank=True, max_length=512)),
            ('notification_preferences', models.JSONField(blank=True, default=dict)),
            ('privacy_settings', models.JSONField(blank=True, default=dict)),
            ('device_info', models.JSONField(blank=True, default=dict)),
            ('last_location', models.JSONField(blank=True, default=dict)),
            ('last_login_ip', models.GenericIPAddressField(blank=True, null=True)),
            ('login_count', models.PositiveIntegerField(default=0)),
            ('metadata', models.JSONField(blank=True, default=dict)),
            ('created_at', models.DateTimeField(auto_now_add=True)),
            ('updated_at', models.DateTimeField(auto_now=True)),
            ('deleted_at', models.DateTimeField(blank=True, null=True)),
            ('is_deleted', models.BooleanField(default=False)),
            ('first_name', models.CharField(blank=True, max_length=150, verbose_name='first name')),
            ('last_name', models.CharField(blank=True, max_length=150, verbose_name='last name')),
            ('is_staff', models.BooleanField(default=False, help_text='Designates whether the user can log into this admin site.', verbose_name='staff status')),
            ('is_active', models.BooleanField(default=True, help_text='Designates whether this user should be treated as active. Unselect this instead of deleting accounts.', verbose_name='active')),
            ('date_joined', models.DateTimeField(default=django.utils.timezone.now, verbose_name='date joined')),
            ('groups', models.ManyToManyField(blank=True, help_text='The groups this user belongs to. A user will get all permissions granted to each of their groups.', related_name='user_set', related_query_name='user', to='auth.Group', verbose_name='groups')),
            ('user_permissions', models.ManyToManyField(blank=True, help_text='Specific permissions for this user.', related_name='user_set', related_query_name='user', to='auth.Permission', verbose_name='user permissions')),
        ],
        options={
            'db_table': 'users',
            'indexes': [
                models.Index(fields=['email'], name='users_email_idx'),
                models.Index(fields=['phone'], name='users_phone_idx'),
                models.Index(fields=['role'], name='users_role_idx'),
                models.Index(fields=['status'], name='users_status_idx'),
                models.Index(fields=['created_at'], name='users_created_at_idx'),
            ],
        },
    ),'''
])

print("Done writing users migration")
