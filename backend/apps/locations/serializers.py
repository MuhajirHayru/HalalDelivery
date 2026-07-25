from rest_framework import serializers
from .models import Country, State, City, Zone, Neighborhood, Address


class CountrySerializer(serializers.ModelSerializer):
    class Meta:
        model = Country
        fields = ('id', 'name', 'code', 'phone_code', 'currency', 'is_active')
        read_only_fields = ('id',)


class StateSerializer(serializers.ModelSerializer):
    class Meta:
        model = State
        fields = ('id', 'name', 'code', 'country', 'is_active')
        read_only_fields = ('id',)


class CitySerializer(serializers.ModelSerializer):
    class Meta:
        model = City
        fields = ('id', 'name', 'state', 'latitude', 'longitude', 'is_active', 'delivery_enabled', 'base_delivery_fee')
        read_only_fields = ('id',)


class ZoneSerializer(serializers.ModelSerializer):
    class Meta:
        model = Zone
        fields = ('id', 'name', 'code', 'city', 'delivery_fee', 'is_active')
        read_only_fields = ('id',)


class NeighborhoodSerializer(serializers.ModelSerializer):
    class Meta:
        model = Neighborhood
        fields = ('id', 'name', 'city', 'zone', 'latitude', 'longitude', 'is_active')
        read_only_fields = ('id',)


class AddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Address
        fields = ('id', 'user', 'label', 'address_type', 'street', 'building', 'apartment', 'floor',
                  'landmark', 'delivery_instructions', 'city', 'zone', 'neighborhood', 'location',
                  'postal_code', 'is_default', 'contact_name', 'contact_phone', 'created_at', 'updated_at')
        read_only_fields = ('id', 'user', 'created_at', 'updated_at')