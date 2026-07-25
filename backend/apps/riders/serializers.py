from rest_framework import serializers
from .models import RiderProfile, Vehicle, RiderLocation, RiderVerification, RiderEarning


class VehicleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vehicle
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at', 'is_verified', 'verified_at')


class RiderProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = RiderProfile
        fields = '__all__'
        read_only_fields = ('id', 'rider', 'total_deliveries', 'completed_deliveries', 'cancelled_deliveries', 'rating', 'total_earnings', 'current_balance', 'available_balance', 'created_at', 'updated_at')


class RiderLocationSerializer(serializers.ModelSerializer):
    class Meta:
        model = RiderLocation
        fields = ('id', 'rider', 'latitude', 'longitude', 'accuracy', 'heading', 'speed', 'battery', 'location', 'ip_address', 'device_info', 'created_at')
        read_only_fields = ('id', 'rider', 'created_at')


class RiderVerificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = RiderVerification
        fields = '__all__'
        read_only_fields = ('id', 'rider', 'reviewed_at', 'reviewed_by', 'created_at')


class RiderEarningSerializer(serializers.ModelSerializer):
    class Meta:
        model = RiderEarning
        fields = '__all__'
        read_only_fields = ('id', 'rider', 'created_at')