from django.db import models
from django.utils import timezone
from core.base import BaseModel


class PlatformSettings(models.Model):
    key = models.CharField(max_length=255, unique=True)
    value = models.TextField()
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'settings_platform'
        ordering = ['key']

    def __str__(self):
        return self.key


class TaxRate(models.Model):
    name = models.CharField(max_length=255)
    rate = models.DecimalField(max_digits=5, decimal_places=2, help_text='Percentage rate')
    country = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'settings_tax_rate'
        ordering = ['country', 'name']

    def __str__(self):
        return f'{self.name} - {self.rate}%'


class DeliveryZoneConfig(models.Model):
    zone = models.ForeignKey('locations.Zone', on_delete=models.CASCADE, related_name='delivery_configs')
    fee = models.DecimalField(max_digits=8, decimal_places=2, default=0.00)
    min_order = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    max_distance = models.FloatField(default=10.0, help_text='Maximum distance in km')
    estimated_time = models.PositiveIntegerField(default=30, help_text='Estimated delivery time in minutes')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'settings_delivery_zone'
        ordering = ['zone']
        unique_together = ('zone',)

    def __str__(self):
        return f'{self.zone.name} - {self.fee}'
