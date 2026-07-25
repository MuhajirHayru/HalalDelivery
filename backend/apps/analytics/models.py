from django.db import models
from django.conf import settings
from django.utils import timezone
from core.base import BaseModel


class EventType(models.TextChoices):
    PAGE_VIEW = 'PAGE_VIEW', 'Page View'
    ORDER_PLACED = 'ORDER_PLACED', 'Order Placed'
    RESTAURANT_VIEW = 'RESTAURANT_VIEW', 'Restaurant View'
    SEARCH = 'SEARCH', 'Search'
    CART_ADD = 'CART_ADD', 'Cart Add'
    CHECKOUT_START = 'CHECKOUT_START', 'Checkout Start'
    PAYMENT_COMPLETED = 'PAYMENT_COMPLETED', 'Payment Completed'
    REVIEW_SUBMITTED = 'REVIEW_SUBMITTED', 'Review Submitted'


class AnalyticsEvent(models.Model):
    event_type = models.CharField(max_length=30, choices=EventType.choices)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='analytics_events')
    session_id = models.CharField(max_length=255, blank=True)
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    user_agent = models.TextField(blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'analytics_event'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['event_type', 'created_at']),
            models.Index(fields=['user', 'created_at']),
            models.Index(fields=['session_id']),
        ]

    def __str__(self):
        return f'{self.event_type} - {self.user}'


class DailyAnalytics(models.Model):
    date = models.DateField()
    event_type = models.CharField(max_length=30, choices=EventType.choices)
    count = models.PositiveIntegerField(default=0)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'analytics_daily'
        ordering = ['-date']
        unique_together = ('date', 'event_type')

    def __str__(self):
        return f'{self.date} - {self.event_type}: {self.count}'


class RestaurantAnalytics(models.Model):
    restaurant = models.ForeignKey('restaurants.Restaurant', on_delete=models.CASCADE, related_name='analytics')
    date = models.DateField()
    orders_count = models.PositiveIntegerField(default=0)
    revenue = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    customers_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'analytics_restaurant'
        ordering = ['-date']
        unique_together = ('restaurant', 'date')

    def __str__(self):
        return f'{self.restaurant.name} - {self.date}'


class RiderAnalytics(models.Model):
    rider = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='analytics')
    date = models.DateField()
    deliveries_count = models.PositiveIntegerField(default=0)
    earnings = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    hours_worked = models.FloatField(default=0.0)
    rating = models.DecimalField(max_digits=3, decimal_places=2, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'analytics_rider'
        ordering = ['-date']
        unique_together = ('rider', 'date')

    def __str__(self):
        return f'{self.rider.email} - {self.date}'
