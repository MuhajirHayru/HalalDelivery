from django.db import models
from django.conf import settings
from django.utils import timezone
from core.base import BaseModel


class DeliveryStatus(models.TextChoices):
    PENDING = 'PENDING', 'Pending'
    ASSIGNED = 'ASSIGNED', 'Assigned'
    ACCEPTED = 'ACCEPTED', 'Accepted'
    REJECTED = 'REJECTED', 'Rejected'
    PICKING_UP = 'PICKING_UP', 'Picking Up'
    PICKED_UP = 'PICKED_UP', 'Picked Up'
    ON_THE_WAY = 'ON_THE_WAY', 'On the Way'
    ARRIVED = 'ARRIVED', 'Arrived'
    DELIVERED = 'DELIVERED', 'Delivered'
    FAILED = 'FAILED', 'Failed'
    CANCELLED = 'CANCELLED', 'Cancelled'


class Delivery(BaseModel):
    order = models.OneToOneField('orders.Order', on_delete=models.CASCADE, related_name='delivery')
    rider = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True, related_name='deliveries')
    status = models.CharField(max_length=20, choices=DeliveryStatus.choices, default=DeliveryStatus.PENDING)
    pickup_instructions = models.TextField(blank=True)
    dropoff_instructions = models.TextField(blank=True)
    pickup_location = models.JSONField(default=dict, blank=True)
    dropoff_location = models.JSONField(default=dict, blank=True)
    distance_km = models.FloatField(blank=True, null=True)
    estimated_duration_minutes = models.PositiveIntegerField(blank=True, null=True)
    earned_amount = models.DecimalField(max_digits=8, decimal_places=2, default=0.00)
    tip_amount = models.DecimalField(max_digits=8, decimal_places=2, default=0.00)
    payment_status = models.CharField(max_length=20, choices=(('PENDING', 'Pending'), ('PAID', 'Paid')), default='PENDING')
    assigned_at = models.DateTimeField(blank=True, null=True)
    accepted_at = models.DateTimeField(blank=True, null=True)
    picked_up_at = models.DateTimeField(blank=True, null=True)
    arrived_at = models.DateTimeField(blank=True, null=True)
    delivered_at = models.DateTimeField(blank=True, null=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'delivery_delivery'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['rider', 'status']),
            models.Index(fields=['order']),
        ]

    def __str__(self):
        return f'Delivery #{self.order.order_number} - {self.status}'


class DeliveryTracking(models.Model):
    delivery = models.ForeignKey(Delivery, on_delete=models.CASCADE, related_name='tracking_points')
    latitude = models.FloatField()
    longitude = models.FloatField()
    accuracy = models.FloatField(blank=True, null=True)
    speed = models.FloatField(blank=True, null=True)
    heading = models.FloatField(blank=True, null=True)
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'delivery_tracking'
        ordering = ['-recorded_at']
        indexes = [
            models.Index(fields=['delivery', 'recorded_at']),
        ]


class DeliveryProof(models.Model):
    delivery = models.ForeignKey(Delivery, on_delete=models.CASCADE, related_name='proofs')
    photo = models.ImageField(upload_to='delivery/proofs/', blank=True, null=True)
    signature = models.ImageField(upload_to='delivery/signatures/', blank=True, null=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'delivery_proof'


class DeliverySLA(models.Model):
    RESTAURANT_STATUS_CHOICES = (
        ('PENDING', 'Pending'),
        ('CONFIRMED', 'Confirmed'),
        ('PREPARING', 'Preparing'),
        ('READY', 'Ready for Pickup'),
        ('PICKED_UP', 'Picked Up'),
        ('ON_THE_WAY', 'On the Way'),
        ('DELIVERED', 'Delivered'),
        ('CANCELLED', 'Cancelled'),
    )
    delivery = models.ForeignKey(Delivery, on_delete=models.CASCADE, related_name='sla_events')
    event_type = models.CharField(max_length=20, choices=RESTAURANT_STATUS_CHOICES)
    event_time = models.DateTimeField(auto_now_add=True)
    target_time = models.DateTimeField(blank=True, null=True)
    breach = models.BooleanField(default=False)