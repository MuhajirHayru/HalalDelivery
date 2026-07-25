from rest_framework import serializers
from .models import PlatformSettings, TaxRate, DeliveryZoneConfig


class PlatformSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlatformSettings
        fields = ('id', 'key', 'value', 'description', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')


class TaxRateSerializer(serializers.ModelSerializer):
    class Meta:
        model = TaxRate
        fields = ('id', 'name', 'rate', 'country', 'is_active', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')


class DeliveryZoneConfigSerializer(serializers.ModelSerializer):
    class Meta:
        model = DeliveryZoneConfig
        fields = ('id', 'zone', 'fee', 'min_order', 'max_distance', 'estimated_time', 'is_active', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')
