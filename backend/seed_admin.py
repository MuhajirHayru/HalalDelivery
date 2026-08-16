import os, django
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings.base'
django.setup()
from apps.accounts.models import User, AdminProfile

if User.objects.filter(email='muhajir@halaldelivery.com').exists():
    u = User.objects.get(email='muhajir@halaldelivery.com')
    u.set_password('123456')
    u.role = 'SUPER_ADMIN'
    u.full_name = 'Muhajir'
    u.is_verified = True
    u.is_staff = True
    u.is_superuser = True
    u.is_active = True
    u.save()
    print(f'Updated admin: {u.email} role={u.role}')
else:
    u = User.objects.create_superuser(email='muhajir@halaldelivery.com', password='123456')
    u.full_name = 'Muhajir'
    u.save()
    print(f'Created admin: {u.email} role={u.role}')

AdminProfile.objects.get_or_create(user=u)
print('Done')
