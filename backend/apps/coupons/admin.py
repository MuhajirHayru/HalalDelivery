from django.contrib import admin
from .models import Coupon, CouponUsage


@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = ('code', 'restaurant', 'discount_type', 'discount_value', 'is_active', 'valid_from', 'valid_to', 'used_count')
    list_filter = ('discount_type', 'is_active', 'valid_from', 'valid_to')
    search_fields = ('code', 'restaurant__name', 'description')
    readonly_fields = ('used_count', 'created_at', 'updated_at')


@admin.register(CouponUsage)
class CouponUsageAdmin(admin.ModelAdmin):
    list_display = ('coupon', 'user', 'order', 'discount_amount', 'created_at')
    list_filter = ('coupon', 'created_at')
    search_fields = ('coupon__code', 'user__email', 'order__order_number')
    readonly_fields = ('created_at',)
