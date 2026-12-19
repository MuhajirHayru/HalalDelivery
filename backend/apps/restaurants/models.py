from django.conf import settings
from django.db import models
from django.utils.text import slugify
from core.base import BaseModel, ActiveQuerySet, ActiveManager, PointField, HAS_GEODJANGO


class RestaurantStatus(models.TextChoices):
    PENDING = 'PENDING', 'Pending Approval'
    APPROVED = 'APPROVED', 'Approved'
    REJECTED = 'REJECTED', 'Rejected'
    SUSPENDED = 'SUSPENDED', 'Suspended'
    INACTIVE = 'INACTIVE', 'Inactive'


class RestaurantType(models.TextChoices):
    FAST_FOOD = 'FAST_FOOD', 'Fast Food'
    FINE_DINING = 'FINE_DINING', 'Fine Dining'
    CAFE = 'CAFE', 'Café'
    BAKERY = 'BAKERY', 'Bakery'
    STREET_FOOD = 'STREET_FOOD', 'Street Food'
    CLOUD_KITCHEN = 'CLOUD_KITCHEN', 'Cloud Kitchen'
    OTHER = 'OTHER', 'Other'


class Restaurant(BaseModel):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='restaurants')
    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True)
    brand_name = models.CharField(max_length=255, blank=True)
    description = models.TextField(blank=True)
    restaurant_type = models.CharField(max_length=20, choices=RestaurantType.choices, default=RestaurantType.OTHER)
    cuisine_types = models.JSONField(default=list, blank=True, help_text='List of cuisine types')
    logo = models.ImageField(upload_to='restaurants/logos/', blank=True, null=True)
    cover_image = models.ImageField(upload_to='restaurants/covers/', blank=True, null=True)
    banner_image = models.ImageField(upload_to='restaurants/banners/', blank=True, null=True)
    gallery = models.JSONField(default=list, blank=True, help_text='List of image URLs')
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    website = models.URLField(blank=True)
    facebook = models.URLField(blank=True)
    instagram = models.URLField(blank=True)
    twitter = models.URLField(blank=True)
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0.00)
    review_count = models.PositiveIntegerField(default=0)
    is_verified = models.BooleanField(default=False)
    halal_certified = models.BooleanField(default=False)
    halal_certificate_url = models.URLField(blank=True)
    business_license = models.CharField(max_length=100, blank=True)
    tax_number = models.CharField(max_length=100, blank=True)
    street = models.CharField(max_length=255)
    city = models.CharField(max_length=100, blank=True)
    zone = models.CharField(max_length=100, blank=True)
    location = PointField(srid=4326, null=True, blank=True)
    postal_code = models.CharField(max_length=20, blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    google_place_id = models.CharField(max_length=255, blank=True)
    delivery_radius_km = models.FloatField(default=5.0)
    delivery_fee = models.DecimalField(max_digits=6, decimal_places=2, default=0.00)
    minimum_order = models.DecimalField(max_digits=8, decimal_places=2, default=0.00)
    estimated_prep_time = models.PositiveIntegerField(default=30, help_text='Minutes')
    opening_hours = models.JSONField(default=dict, blank=True)
    is_open_now = models.BooleanField(default=True)
    accepts_orders = models.BooleanField(default=True)
    commission_rate = models.DecimalField(max_digits=5, decimal_places=2, default=10.00)
    status = models.CharField(max_length=20, choices=RestaurantStatus.choices, default=RestaurantStatus.PENDING)
    rejection_reason = models.TextField(blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    objects = models.Manager()
    active = ActiveManager()

    class Meta:
        db_table = 'restaurants_restaurant'
        ordering = ['-rating', '-created_at']
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['status']),
            models.Index(fields=['city']),
            models.Index(fields=['rating']),
            models.Index(fields=['is_verified']),
        ]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        previous = None
        if self.pk:
            try:
                previous = Restaurant.objects.get(pk=self.pk)
            except Restaurant.DoesNotExist:
                pass
        if HAS_GEODJANGO and self.latitude and self.longitude:
            moved = previous is not None and (
                previous.latitude != self.latitude or previous.longitude != self.longitude
            )
            if moved or not self.location:
                from django.contrib.gis.geos import Point
                self.location = Point(self.longitude, self.latitude, srid=4326)
        if not self.slug:
            self.slug = self._unique_slug()
        super().save(*args, **kwargs)
        if previous is not None:
            for field_name in ('logo', 'cover_image', 'banner_image'):
                old_field = getattr(previous, field_name)
                new_field = getattr(self, field_name)
                if old_field and (new_field is None or old_field.name != new_field.name):
                    old_field.delete(save=False)

    def _unique_slug(self):
        """Built from the name when a restaurant is created without a slug; a
        number is added if another restaurant already has it."""
        base = slugify(self.name)[:240] or 'restaurant'
        slug, suffix = base, 2
        while Restaurant.objects.filter(slug=slug).exclude(pk=self.pk).exists():
            slug = f'{base}-{suffix}'
            suffix += 1
        return slug

    @property
    def is_active(self):
        return self.status == RestaurantStatus.APPROVED and self.is_open_now and not self.is_deleted


class RestaurantStaff(models.Model):
    restaurant = models.ForeignKey(
        Restaurant, on_delete=models.CASCADE, related_name='staff', related_query_name='staff_member'
    )
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='staff_memberships')
    can_manage_menu = models.BooleanField(default=True)
    can_manage_orders = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'restaurants_staff'
        unique_together = [('restaurant', 'user')]
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user_id} @ {self.restaurant_id}'


class FavoriteRestaurant(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='favorite_restaurants')
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name='favorited_by')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'restaurants_favorite_restaurant'
        unique_together = [('user', 'restaurant')]
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.email} -> {self.restaurant.name}'