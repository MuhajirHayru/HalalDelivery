from django.db import models
from django.conf import settings
from django.utils import timezone
from core.base import BaseModel


class NotificationType(models.TextChoices):
    ORDER_STATUS = 'ORDER_STATUS', 'Order Status'
    PROMOTION = 'PROMOTION', 'Promotion'
    SYSTEM = 'SYSTEM', 'System'
    MESSAGE = 'MESSAGE', 'Message'
    DELIVERY = 'DELIVERY', 'Delivery'


class NotificationChannel(models.TextChoices):
    PUSH = 'PUSH', 'Push'
    EMAIL = 'EMAIL', 'Email'
    SMS = 'SMS', 'SMS'
    IN_APP = 'IN_APP', 'In-App'


class Notification(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications')
    notification_type = models.CharField(max_length=20, choices=NotificationType.choices)
    title = models.CharField(max_length=255)
    body = models.TextField(blank=True)
    data = models.JSONField(default=dict, blank=True)
    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(blank=True, null=True)
    channel = models.CharField(max_length=20, choices=NotificationChannel.choices, default=NotificationChannel.IN_APP)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'notifications_notification'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'is_read', 'created_at']),
        ]

    def __str__(self):
        return f'{self.user.email} - {self.title}'


class NotificationTemplate(models.Model):
    name = models.CharField(max_length=255)
    notification_type = models.CharField(max_length=20, choices=NotificationType.choices)
    title_template = models.CharField(max_length=255)
    body_template = models.TextField()
    channel = models.CharField(max_length=20, choices=NotificationChannel.choices)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'notifications_template'
        ordering = ['name']

    def __str__(self):
        return self.name


class PushNotification(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='push_notifications')
    notification = models.OneToOneField(Notification, on_delete=models.CASCADE, related_name='push')
    device_token = models.CharField(max_length=512)
    title = models.CharField(max_length=255)
    body = models.TextField(blank=True)
    data = models.JSONField(default=dict, blank=True)
    is_sent = models.BooleanField(default=False)
    sent_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'notifications_push'
        ordering = ['-created_at']

    def __str__(self):
        return f'Push to {self.user.email}'
