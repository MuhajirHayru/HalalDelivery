from django.contrib import admin
from .models import AnalyticsEvent, DailyAnalytics, RestaurantAnalytics, RiderAnalytics


@admin.register(AnalyticsEvent)
class AnalyticsEventAdmin(admin.ModelAdmin):
    list_display = ('event_type', 'user', 'session_id', 'ip_address', 'created_at')
    list_filter = ('event_type', 'created_at')
    search_fields = ('session_id', 'user__email', 'ip_address')
    readonly_fields = ('created_at',)


@admin.register(DailyAnalytics)
class DailyAnalyticsAdmin(admin.ModelAdmin):
    list_display = ('date', 'event_type', 'count', 'created_at')
    list_filter = ('event_type', 'date')
    search_fields = ('event_type',)


@admin.register(RestaurantAnalytics)
class RestaurantAnalyticsAdmin(admin.ModelAdmin):
    list_display = ('restaurant', 'date', 'orders_count', 'revenue', 'customers_count')
    list_filter = ('date', 'restaurant')
    search_fields = ('restaurant__name',)


@admin.register(RiderAnalytics)
class RiderAnalyticsAdmin(admin.ModelAdmin):
    list_display = ('rider', 'date', 'deliveries_count', 'earnings', 'hours_worked', 'rating')
    list_filter = ('date', 'rider')
    search_fields = ('rider__email',)
