from django.contrib import admin
from .models import Restaurant


@admin.register(Restaurant)
class RestaurantAdmin(admin.ModelAdmin):
    list_display = ('name', 'owner', 'city', 'status', 'is_verified', 'rating', 'is_active')
    list_filter = ('status', 'is_verified', 'halal_certified', 'city', 'created_at')
    search_fields = ('name', 'slug', 'phone', 'email', 'owner__email')
    readonly_fields = ('slug', 'rating', 'review_count', 'created_at', 'updated_at')
    raw_id_fields = ('owner', 'city', 'zone')