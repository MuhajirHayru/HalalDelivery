from django.db import models
from django.conf import settings


class City(models.Model):
    name = models.CharField(max_length=255)
    country = models.CharField(max_length=100, blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = 'locations'
        ordering = ['name']

    def __str__(self):
        return self.name


class Zone(models.Model):
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name='zones')
    name = models.CharField(max_length=255)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = 'locations'
        ordering = ['name']

    def __str__(self):
        return f'{self.city.name} - {self.name}'


class Address(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True, related_name='addresses'
    )
    label = models.CharField(max_length=100, blank=True)
    street = models.CharField(max_length=255, blank=True)
    city = models.ForeignKey(City, on_delete=models.SET_NULL, null=True, blank=True)
    zone = models.ForeignKey(Zone, on_delete=models.SET_NULL, null=True, blank=True)
    postal_code = models.CharField(max_length=20, blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    extra = models.JSONField(default=dict, blank=True)
    is_default = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = 'locations'

    def __str__(self):
        return self.label or self.street or str(self.id)

    @property
    def address_text(self):
        parts = [self.street]
        if self.zone_id:
            parts.append(self.zone.name)
        if self.city_id:
            parts.append(self.city.name)
        if self.postal_code:
            parts.append(self.postal_code)
        return ', '.join(p for p in parts if p)
