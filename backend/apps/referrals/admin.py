from django.contrib import admin
from .models import Referral, ReferralReward


@admin.register(Referral)
class ReferralAdmin(admin.ModelAdmin):
    list_display = ('referrer', 'referred', 'code', 'is_used', 'created_at')
    list_filter = ('is_used', 'created_at')
    search_fields = ('referrer__email', 'referred__email', 'code')


@admin.register(ReferralReward)
class ReferralRewardAdmin(admin.ModelAdmin):
    list_display = ('referral', 'user', 'reward_type', 'amount', 'is_paid', 'created_at')
    list_filter = ('reward_type', 'is_paid', 'created_at')
    search_fields = ('referral__code', 'user__email')
