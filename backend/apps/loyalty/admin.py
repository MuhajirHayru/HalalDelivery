from django.contrib import admin
from .models import LoyaltyProgram, LoyaltyPoint, LoyaltyReward


@admin.register(LoyaltyProgram)
class LoyaltyProgramAdmin(admin.ModelAdmin):
    list_display = ('name', 'points_per_order', 'point_value', 'min_points_to_redeem', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'description')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(LoyaltyPoint)
class LoyaltyPointAdmin(admin.ModelAdmin):
    list_display = ('user', 'program', 'points', 'transaction_type', 'expires_at', 'created_at')
    list_filter = ('transaction_type', 'program', 'created_at')
    search_fields = ('user__email', 'reference', 'description')
    readonly_fields = ('created_at',)


@admin.register(LoyaltyReward)
class LoyaltyRewardAdmin(admin.ModelAdmin):
    list_display = ('program', 'name', 'points_required', 'reward_type', 'reward_value', 'is_active')
    list_filter = ('reward_type', 'is_active', 'program')
    search_fields = ('name', 'description')
    readonly_fields = ('created_at', 'updated_at')
