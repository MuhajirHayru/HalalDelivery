from django.db import models
from django.conf import settings
from core.base import BaseModel, ActiveQuerySet, ActiveManager
from decimal import Decimal


class VehicleType(models.TextChoices):
    MOTORCYCLE = 'MOTORCYCLE', 'Motorcycle'
    SCOOTER = 'SCOOTER', 'Scooter'
    BICYCLE = 'BICYCLE', 'Bicycle'
    CAR = 'CAR', 'Car'
    VAN = 'VAN', 'Van'
    WALKING = 'WALKING', 'Walking'


class RiderStatus(models.TextChoices):
    OFFLINE = 'OFFLINE', 'Offline'
    AVAILABLE = 'AVAILABLE', 'Available'
    BUSY = 'BUSY', 'Busy'
    ON_DELIVERY = 'ON_DELIVERY', 'On Delivery'
    SUSPENDED = 'SUSPENDED', 'Suspended'


class Vehicle(models.Model):
    rider = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='vehicles')
    vehicle_type = models.CharField(max_length=20, choices=VehicleType.choices)
    make = models.CharField(max_length=100, blank=True)
    model = models.CharField(max_length=100, blank=True)
    year = models.PositiveIntegerField(blank=True, null=True)
    color = models.CharField(max_length=50, blank=True)
    license_plate = models.CharField(max_length=50)
    registration_number = models.CharField(max_length=50, blank=True)
    insurance_number = models.CharField(max_length=50, blank=True)
    documents = models.JSONField(default=list, blank=True)
    is_active = models.BooleanField(default=True)
    is_verified = models.BooleanField(default=False)
    verified_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'riders_vehicle'

    def __str__(self):
        return f'{self.vehicle_type} - {self.license_plate}'


class RiderProfile(models.Model):
    rider = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='rider_profile')
    status = models.CharField(max_length=20, choices=RiderStatus.choices, default=RiderStatus.OFFLINE)
    is_available = models.BooleanField(default=False)
    license_number = models.CharField(max_length=50, blank=True)
    license_expiry = models.DateField(blank=True, null=True)
    documents = models.JSONField(default=list, blank=True)
    is_verified = models.BooleanField(default=False)
    verified_at = models.DateTimeField(blank=True, null=True)
    total_deliveries = models.PositiveIntegerField(default=0)
    completed_deliveries = models.PositiveIntegerField(default=0)
    cancelled_deliveries = models.PositiveIntegerField(default=0)
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0.00)
    total_earnings = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    total_withdrawn = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    current_balance = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    available_balance = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    last_location = models.JSONField(default=dict, blank=True)
    heading = models.FloatField(blank=True, null=True)
    speed = models.FloatField(blank=True, null=True)
    battery = models.PositiveIntegerField(blank=True, null=True)
    last_seen = models.DateTimeField(blank=True, null=True)
    preferences = models.JSONField(default=dict, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'riders_rider_profile'

    def __str__(self):
        return f'Rider: {self.rider.email}'


class RiderLocation(BaseModel):
    rider = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='rider_locations')
    latitude = models.FloatField()
    longitude = models.FloatField()
    accuracy = models.FloatField(blank=True, null=True)
    heading = models.FloatField(blank=True, null=True)
    speed = models.FloatField(blank=True, null=True)
    battery = models.PositiveIntegerField(blank=True, null=True)
    location = models.JSONField(default=dict, blank=True)
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    device_info = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'riders_rider_location'
        indexes = [
            models.Index(fields=['rider', 'created_at']),
        ]

    def __str__(self):
        return f'{self.rider.email} - {self.latitude}, {self.longitude}'


class RiderVerification(models.Model):
    DOCUMENT_TYPE_CHOICES = (
        ('ID_CARD', 'ID Card'),
        ('PASSPORT', 'Passport'),
        ('DRIVING_LICENSE', 'Driving License'),
        ('VEHICLE_REGISTRATION', 'Vehicle Registration'),
        ('INSURANCE', 'Insurance'),
        ('BACKGROUND_CHECK', 'Background Check'),
        ('HALAL_CERTIFICATE', 'Halal Certificate'),
    )
    STATUS_CHOICES = (
        ('PENDING', 'Pending'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
    )
    rider = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='verifications')
    document_type = models.CharField(max_length=30, choices=DOCUMENT_TYPE_CHOICES)
    document_number = models.CharField(max_length=100)
    document_photo = models.ImageField(upload_to='riders/verifications/')
    expiry_date = models.DateField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    rejection_reason = models.TextField(blank=True)
    reviewed_at = models.DateTimeField(blank=True, null=True)
    reviewed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='reviewed_verifications')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'riders_verification'


class RiderEarning(models.Model):
    EARNING_TYPE_CHOICES = (
        ('DELIVERY', 'Delivery'),
        ('TIP', 'Tip'),
        ('BONUS', 'Bonus'),
        ('PAYMENT', 'Payment'),
        ('WITHDRAWAL', 'Withdrawal'),
    )
    rider = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='earnings')
    delivery = models.ForeignKey('orders.Order', on_delete=models.CASCADE, null=True, blank=True, related_name='rider_earnings')
    earning_type = models.CharField(max_length=20, choices=EARNING_TYPE_CHOICES, default='DELIVERY')
    amount = models.DecimalField(max_digits=8, decimal_places=2)
    currency = models.CharField(max_length=10, default='USD')
    notes = models.TextField(blank=True)
    is_paid = models.BooleanField(default=False)
    paid_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'riders_earning'
        ordering = ['-created_at']