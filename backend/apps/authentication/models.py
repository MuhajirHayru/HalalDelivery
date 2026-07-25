from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
import secrets
import string

User = get_user_model()


def generate_otp(length=6):
    return ''.join(secrets.choice(string.digits) for _ in range(length))


class OTP(models.Model):
    PURPOSE_CHOICES = (
        ('LOGIN', 'Login'),
        ('REGISTER', 'Register'),
        ('PASSWORD_RESET', 'Password Reset'),
        ('VERIFY_EMAIL', 'Verify Email'),
        ('VERIFY_PHONE', 'Verify Phone'),
        ('TWO_FACTOR', 'Two Factor Authentication'),
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='otps')
    email = models.EmailField(blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    code = models.CharField(max_length=10)
    purpose = models.CharField(max_length=20, choices=PURPOSE_CHOICES)
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    user_agent = models.TextField(blank=True)
    attempts = models.PositiveIntegerField(default=0)
    is_used = models.BooleanField(default=False)
    expires_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'authentication_otps'
        indexes = [
            models.Index(fields=['email', 'purpose']),
            models.Index(fields=['phone', 'purpose']),
            models.Index(fields=['code', 'purpose']),
            models.Index(fields=['expires_at']),
        ]

    def __str__(self):
        return f'{self.purpose} - {self.code}'

    def is_valid(self):
        return not self.is_used and self.expires_at > timezone.now()


class LoginAttempt(models.Model):
    email = models.EmailField(blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField(blank=True)
    was_successful = models.BooleanField(default=False)
    attempted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'authentication_login_attempts'
        indexes = [
            models.Index(fields=['email', 'attempted_at']),
            models.Index(fields=['ip_address', 'attempted_at']),
        ]


class PasswordResetToken(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='password_reset_tokens')
    token = models.CharField(max_length=128, unique=True)
    is_used = models.BooleanField(default=False)
    expires_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'authentication_password_reset_tokens'
        indexes = [models.Index(fields=['token', 'user'])]

    @staticmethod
    def generate_token():
        return secrets.token_urlsafe(64)


class TwoFactorSession(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='two_factor_sessions')
    token = models.CharField(max_length=128, unique=True)
    is_verified = models.BooleanField(default=False)
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()

    class Meta:
        db_table = 'authentication_two_factor_sessions'
        indexes = [models.Index(fields=['user', 'is_verified'])]