from rest_framework import serializers
from .models import AnalyticsEvent, DailyAnalytics, RestaurantAnalytics, RiderAnalytics


class AnalyticsEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnalyticsEvent
        fields = ('id', 'event_type', 'user', 'session_id', 'ip_address', 'user_agent', 'metadata', 'created_at')
        read_only_fields = ('id', 'created_at')


class DailyAnalyticsSerializer(serializers.ModelSerializer):
    class Meta:
        model = DailyAnalytics
        fields = ('id', 'date', 'event_type', 'count', 'metadata', 'created_at')
        read_only_fields = ('id', 'created_at')


class RestaurantAnalyticsSerializer(serializers.ModelSerializer):
    class Meta:
        model = RestaurantAnalytics
        fields = ('id', 'restaurant', 'date', 'orders_count', 'revenue', 'customers_count', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')


class RiderAnalyticsSerializer(serializers.ModelSerializer):
    class Meta:
        model = RiderAnalytics
        fields = ('id', 'rider', 'date', 'deliveries_count', 'earnings', 'hours_worked', 'rating', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')
