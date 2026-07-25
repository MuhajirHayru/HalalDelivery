from django.db import models
from django.conf import settings
from django.utils import timezone
from core.base import BaseModel


class Referral(models.Model):
    referrer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='referrals_sent')
    referred = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True, related_name='referrals_received')
    code = models.CharField(max_length=50, unique=True)
    is_used = models.BooleanField(default=False)
    used_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'referrals_referral'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['referrer', 'referred']),
            models.Index(fields=['code']),
        ]

    def __str__(self):
        return f'{self.referrer.email} -> {self.referred.email}'


class ReferralReward(models.Model):
    REWARD_TYPE_CHOICES = (
        ('WALLET', 'Wallet Credit'),
        ('CREDIT', 'Account Credit'),
        ('DISCOUNT', 'Discount Coupon'),
    )
    referral = models.ForeignKey(Referral, on_delete=models.CASCADE, related_name='rewards')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='referral_rewards')
    reward_type = models.CharField(max_length=20, choices=REWARD_TYPE_CHOICES)
    amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    currency = models.CharField(max_length=10, default='USD')
    is_paid = models.BooleanField(default=False)
    paid_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'referrals_reward'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.email} - {self.reward_type} {self.amount}'
