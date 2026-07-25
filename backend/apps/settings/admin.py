from django.contrib import admin
from .models import PlatformSettings, TaxRate, DeliveryZoneConfig


@admin.register(PlatformSettings)
class PlatformSettingsAdmin(admin.ModelAdmin):
    list_display = ('key', 'description', 'created_at', 'updated_at')
    search_fields = ('key', 'value', 'description')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(TaxRate)
class TaxRateAdmin(admin.ModelAdmin):
    list_display = ('name', 'rate', 'country', 'is_active', 'created_at')
    list_filter = ('country', 'is_active')
    search_fields = ('name', 'country')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(DeliveryZoneConfig)
class DeliveryZoneConfigAdmin(admin.ModelAdmin):
    list_display = ('zone', 'fee', 'min_order', 'max_distance', 'estimated_time', 'is_active')
    list_filter = ('is_active', 'zone')
    search_fields = ('zone__name',)
    raw_id_fields = ('zone',)
