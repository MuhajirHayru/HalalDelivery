from django.contrib import admin
from .models import Banner, Slider, PromoBanner


@admin.register(Banner)
class BannerAdmin(admin.ModelAdmin):
    list_display = ('title', 'position', 'is_active', 'sort_order', 'start_date', 'end_date')
    list_filter = ('position', 'is_active', 'start_date', 'end_date')
    search_fields = ('title', 'subtitle', 'link')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Slider)
class SliderAdmin(admin.ModelAdmin):
    list_display = ('title', 'is_active', 'sort_order', 'start_date', 'end_date')
    list_filter = ('is_active', 'start_date', 'end_date')
    search_fields = ('title', 'subtitle', 'link')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(PromoBanner)
class PromoBannerAdmin(admin.ModelAdmin):
    list_display = ('title', 'coupon_code', 'is_active', 'sort_order', 'start_date', 'end_date')
    list_filter = ('is_active', 'start_date', 'end_date')
    search_fields = ('title', 'coupon_code', 'link')
    readonly_fields = ('created_at', 'updated_at')
