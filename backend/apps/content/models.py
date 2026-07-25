from django.db import models
from django.utils import timezone
from core.base import BaseModel


class Banner(models.Model):
    POSITION_CHOICES = (
        ('HOME', 'Home'),
        ('RESTAURANT', 'Restaurant'),
        ('CATEGORY', 'Category'),
        ('UNIVERSAL', 'Universal'),
    )
    title = models.CharField(max_length=255)
    subtitle = models.CharField(max_length=255, blank=True)
    image = models.ImageField(upload_to='content/banners/')
    link = models.URLField(blank=True)
    position = models.CharField(max_length=20, choices=POSITION_CHOICES, default='HOME')
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)
    start_date = models.DateTimeField(default=timezone.now)
    end_date = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'content_banner'
        ordering = ['sort_order', '-created_at']

    def __str__(self):
        return self.title


class Slider(models.Model):
    title = models.CharField(max_length=255)
    subtitle = models.CharField(max_length=255, blank=True)
    images = models.JSONField(default=list)
    link = models.URLField(blank=True)
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)
    start_date = models.DateTimeField(default=timezone.now)
    end_date = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'content_slider'
        ordering = ['sort_order', '-created_at']

    def __str__(self):
        return self.title


class PromoBanner(models.Model):
    title = models.CharField(max_length=255)
    subtitle = models.CharField(max_length=255, blank=True)
    image = models.ImageField(upload_to='content/promo/')
    link = models.URLField(blank=True)
    coupon_code = models.CharField(max_length=50, blank=True)
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)
    start_date = models.DateTimeField(default=timezone.now)
    end_date = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'content_promo_banner'
        ordering = ['sort_order', '-created_at']

    def __str__(self):
        return self.title
