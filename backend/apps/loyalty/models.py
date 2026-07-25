from django.db import models
from django.conf import settings
from django.utils import timezone
from core.base import BaseModel
from decimal import Decimal


class LoyaltyProgram(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    points_per_order = models.PositiveIntegerField(default=10)
    points_per_currency = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal('1.00'))
    point_value = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal('0.01'))
    min_points_to_redeem = models.PositiveIntegerField(default=100)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'loyalty_program'
        ordering = ['-created_at']

    def __str__(self):
        return self.name


class LoyaltyPoint(models.Model):
    TRANSACTION_TYPE_CHOICES = (
        ('EARNED', 'Earned'),
        ('REDEEMED', 'Redeemed'),
        ('EXPIRED', 'Expired'),
        ('ADJUSTED', 'Adjusted'),
    )
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='loyalty_points')
    program = models.ForeignKey(LoyaltyProgram, on_delete=models.CASCADE, related_name='points')
    points = models.DecimalField(max_digits=10, decimal_places=2)
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPE_CHOICES)
    reference = models.CharField(max_length=255, blank=True)
    description = models.TextField(blank=True)
    expires_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'loyalty_point'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'program', 'created_at']),
        ]

    def __str__(self):
        return f'{self.user.email} - {self.points} points'

    @property
    def is_expired(self):
        return self.expires_at and self.expires_at < timezone.now()


class LoyaltyReward(models.Model):
    program = models.ForeignKey(LoyaltyProgram, on_delete=models.CASCADE, related_name='rewards')
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    points_required = models.PositiveIntegerField()
    reward_type = models.CharField(max_length=20, choices=(
        ('DISCOUNT', 'Discount'),
        ('FREE_DELIVERY', 'Free Delivery'),
        ('CREDIT', 'Wallet Credit'),
    ))
    reward_value = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=10, default='USD')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'loyalty_reward'
        ordering = ['points_required']

    def __str__(self):
        return f'{self.name} - {self.points_required} pts'
