from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from apps.accounts.models import AdminProfile

User = get_user_model()


class Command(BaseCommand):
    help = 'Seed the super admin user'

    def handle(self, *args, **options):
        email = 'mujje@gmail.com'
        if User.objects.filter(email=email).exists():
            self.stdout.write(self.style.WARNING(f'Super admin with email {email} already exists. Skipping.'))
            return

        user = User.objects.create_superuser(
            email=email,
            phone='+251912345678',
            password='password12345678',
            full_name='Super Admin',
            role='SUPER_ADMIN',
            is_verified=True,
            is_staff=True,
            is_superuser=True,
            status='ACTIVE',
        )
        AdminProfile.objects.get_or_create(user=user)

        self.stdout.write(self.style.SUCCESS(f'Super admin created successfully: {email}'))
