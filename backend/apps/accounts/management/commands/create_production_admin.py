import os

from django.contrib.auth import get_user_model, password_validation
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import IntegrityError, transaction


class Command(BaseCommand):
    help = 'Create the initial production superuser from environment variables.'

    def handle(self, *args, **options):
        username = os.environ.get('DJANGO_SUPERUSER_USERNAME', '').strip()
        email = os.environ.get('DJANGO_SUPERUSER_EMAIL', '').strip()
        password = os.environ.get('DJANGO_SUPERUSER_PASSWORD', '')

        missing = []
        if not username:
            missing.append('DJANGO_SUPERUSER_USERNAME')
        if not email:
            missing.append('DJANGO_SUPERUSER_EMAIL')
        if not password or not password.strip():
            missing.append('DJANGO_SUPERUSER_PASSWORD')
        if missing:
            raise CommandError(
                'Missing required environment variable(s): ' + ', '.join(missing)
            )

        User = get_user_model()
        email = User._default_manager.normalize_email(email)
        candidate = User(
            username=username,
            email=email,
            role='SUPER_ADMIN',
            status='ACTIVE',
            is_staff=True,
            is_superuser=True,
            is_verified=True,
        )
        candidate.set_password(password)
        try:
            candidate.full_clean(validate_unique=False)
            password_validation.validate_password(password, user=candidate)
        except ValidationError as exc:
            raise CommandError(
                'Configured production admin details or password are invalid.'
            ) from exc

        manager = User._default_manager
        try:
            with transaction.atomic():
                username_match = (
                    manager.select_for_update().filter(username=username).first()
                )
                email_match = manager.select_for_update().filter(email=email).first()

                if username_match is not None or email_match is not None:
                    if (
                        username_match is not None
                        and email_match is not None
                        and username_match.pk == email_match.pk
                        and username_match.is_active
                        and username_match.is_staff
                        and username_match.is_superuser
                        and username_match.role == 'SUPER_ADMIN'
                    ):
                        self.stdout.write(
                            'Production superuser already exists; no changes made.'
                        )
                        return
                    raise CommandError(
                        'An account already uses the configured username or email; '
                        'no changes were made.'
                    )

                manager.create_superuser(
                    email=email,
                    password=password,
                    username=username,
                    role='SUPER_ADMIN',
                    status='ACTIVE',
                    is_staff=True,
                    is_superuser=True,
                    is_verified=True,
                )
        except IntegrityError as exc:
            raise CommandError(
                'A database integrity error prevented creating the production '
                'superuser; no existing account was changed.'
            ) from exc

        self.stdout.write('Production superuser created successfully.')
