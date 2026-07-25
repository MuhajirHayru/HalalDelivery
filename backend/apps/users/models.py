from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.urls import reverse
from phonenumber_field.modelfields import PhoneNumberField


class UserManager(BaseUserManager):
    def create_user(self, email=None, phone=None, password=None, **extra_fields):
        if not email and not phone:
            raise ValueError('Users must have an email or phone')
        if email:
            email = self.normalize_email(email)
        user = self.model(email=email, phone=phone, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password, **extra_fields):
        extra_fields.setdefault('role', 'SUPER_ADMIN')
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_verified', True)
        if extra_fields.get('role') != 'SUPER_ADMIN':
            raise ValueError('Superuser must have SUPER_ADMIN role.')
        return self.create_user(email=email, password=password, **extra_fields)


class User(AbstractUser):
    ROLE_CHOICES = (
        ('SUPER_ADMIN', 'Super Administrator'),
        ('ADMIN', 'System Administrator'),
        ('RESTAURANT_OWNER', 'Restaurant Owner'),
        ('RESTAURANT_STAFF', 'Restaurant Staff'),
        ('DELIVERY_RIDER', 'Delivery Rider'),
        ('CUSTOMER', 'Customer'),
        ('GUEST', 'Guest'),
    )
    STATUS_CHOICES = (
        ('ACTIVE', 'Active'),
        ('SUSPENDED', 'Suspended'),
        ('BANNED', 'Banned'),
        ('PENDING', 'Pending'),
    )
    username = models.CharField(max_length=150, blank=True, null=True, unique=True)
    email = models.EmailField(unique=True, null=True, blank=True)
    phone = PhoneNumberField(unique=True, null=True, blank=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='GUEST')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ACTIVE')
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    cover = models.ImageField(upload_to='covers/', blank=True, null=True)
    full_name = models.CharField(max_length=255, blank=True)
    bio = models.TextField(blank=True)
    date_of_birth = models.DateField(blank=True, null=True)
    gender = models.CharField(max_length=10, choices=(('MALE', 'Male'), ('FEMALE', 'Female'), ('OTHER', 'Other')), blank=True)
    language = models.CharField(max_length=10, default='en')
    currency = models.CharField(max_length=10, default='USD')
    timezone = models.CharField(max_length=50, default='UTC')
    is_verified = models.BooleanField(default=False)
    email_verified = models.BooleanField(default=False)
    phone_verified = models.BooleanField(default=False)
    two_factor_enabled = models.BooleanField(default=False)
    two_factor_secret = models.CharField(max_length=255, blank=True)
    firebase_token = models.CharField(max_length=512, blank=True)
    notification_preferences = models.JSONField(default=dict, blank=True)
    privacy_settings = models.JSONField(default=dict, blank=True)
    device_info = models.JSONField(default=dict, blank=True)
    last_location = models.JSONField(default=dict, blank=True)
    last_login_ip = models.GenericIPAddressField(blank=True, null=True)
    login_count = models.PositiveIntegerField(default=0)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(blank=True, null=True)
    is_deleted = models.BooleanField(default=False)

    objects = UserManager()
    all_objects = models.Manager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    class Meta:
        db_table = 'users'
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['phone']),
            models.Index(fields=['role']),
            models.Index(fields=['status']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return self.email or self.phone or self.username or str(self.id)

    def get_full_name(self):
        return self.full_name or self.email or self.phone

    def get_short_name(self):
        return self.full_name.split(' ')[0] if self.full_name else (self.email or self.phone or '')

    @property
    def is_admin(self):
        return self.role in ('SUPER_ADMIN', 'ADMIN')

    @property
    def is_restaurant(self):
        return self.role in ('RESTAURANT_OWNER', 'RESTAURANT_STAFF')

    @property
    def is_delivery(self):
        return self.role == 'DELIVERY_RIDER'

    @property
    def is_customer(self):
        return self.role == 'CUSTOMER'