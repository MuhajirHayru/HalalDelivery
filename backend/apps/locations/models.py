from django.db import models
from core.base import BaseModel, ActiveQuerySet, ActiveManager, PointField, HAS_GEODJANGO


class Country(BaseModel):
    name = models.CharField(max_length=255)
    code = models.CharField(max_length=3, unique=True)
    phone_code = models.CharField(max_length=10)
    currency = models.CharField(max_length=10, default='USD')
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'locations_countries'
        ordering = ['name']

    def __str__(self):
        return self.name


class State(BaseModel):
    country = models.ForeignKey(Country, on_delete=models.CASCADE, related_name='states')
    name = models.CharField(max_length=255)
    code = models.CharField(max_length=10, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'locations_states'
        ordering = ['name']
        unique_together = ('country', 'name')

    def __str__(self):
        return f'{self.name}, {self.country.name}'


class City(BaseModel):
    state = models.ForeignKey(State, on_delete=models.CASCADE, related_name='cities')
    name = models.CharField(max_length=255)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    delivery_enabled = models.BooleanField(default=True)
    base_delivery_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)

    class Meta:
        db_table = 'locations_cities'
        ordering = ['name']
        unique_together = ('state', 'name')

    def __str__(self):
        return f'{self.name}, {self.state.name}'


class Zone(BaseModel):
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name='zones')
    name = models.CharField(max_length=255)
    code = models.CharField(max_length=20, blank=True)
    delivery_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'locations_zones'
        ordering = ['name']

    def __str__(self):
        return f'{self.name}, {self.city.name}'


class Neighborhood(BaseModel):
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name='neighborhoods')
    zone = models.ForeignKey(Zone, on_delete=models.CASCADE, related_name='neighborhoods', null=True, blank=True)
    name = models.CharField(max_length=255)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'locations_neighborhoods'
        ordering = ['name']


class Address(BaseModel):
    ADDRESS_TYPE_CHOICES = (
        ('HOME', 'Home'),
        ('WORK', 'Work'),
        ('OTHER', 'Other'),
    )
    user = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='addresses')
    label = models.CharField(max_length=100, default='Home')
    address_type = models.CharField(max_length=20, choices=ADDRESS_TYPE_CHOICES, default='HOME')
    street = models.CharField(max_length=255)
    building = models.CharField(max_length=255, blank=True)
    apartment = models.CharField(max_length=100, blank=True)
    floor = models.CharField(max_length=50, blank=True)
    landmark = models.CharField(max_length=255, blank=True)
    delivery_instructions = models.TextField(blank=True)
    city = models.ForeignKey(City, on_delete=models.SET_NULL, null=True, blank=True)
    zone = models.ForeignKey(Zone, on_delete=models.SET_NULL, null=True, blank=True)
    neighborhood = models.ForeignKey(Neighborhood, on_delete=models.SET_NULL, null=True, blank=True)
    location = PointField(srid=4326, null=True, blank=True)
    postal_code = models.CharField(max_length=20, blank=True)
    is_default = models.BooleanField(default=False)
    contact_name = models.CharField(max_length=255, blank=True)
    contact_phone = models.CharField(max_length=20, blank=True)

    class Meta:
        db_table = 'locations_addresses'
        ordering = ['-created_at']
        if HAS_GEODJANGO:
            indexes = [models.Index(fields=['location'])]

    def __str__(self):
        return f'{self.street} - {self.user}'

    def save(self, *args, **kwargs):
        if not self.is_default:
            if not Address.objects.filter(user=self.user, is_default=True).exists():
                self.is_default = True
        if HAS_GEODJANGO and self.latitude and self.longitude and not self.location:
            self.location = Point(self.longitude, self.latitude, srid=4326)
        super().save(*args, **kwargs)