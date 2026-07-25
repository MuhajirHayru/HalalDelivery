from rest_framework import serializers
from .models import Restaurant


class RestaurantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Restaurant
        fields = ('id', 'owner', 'name', 'slug', 'brand_name', 'description', 'restaurant_type',
                  'cuisine_types', 'logo', 'cover_image', 'banner_image', 'gallery', 'phone', 'email',
                  'website', 'facebook', 'instagram', 'twitter', 'rating', 'review_count',
                  'is_verified', 'halal_certified', 'halal_certificate_url', 'street', 'city', 'zone',
                  'location', 'postal_code', 'latitude', 'longitude', 'google_place_id',
                  'delivery_radius_km', 'delivery_fee', 'minimum_order', 'estimated_prep_time',
                  'opening_hours', 'is_open_now', 'accepts_orders', 'status', 'rejection_reason',
                  'metadata', 'created_at', 'updated_at', 'is_active')
        read_only_fields = ('id', 'slug', 'rating', 'review_count', 'owner', 'created_at', 'updated_at')


class RestaurantCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Restaurant
        fields = ('name', 'description', 'restaurant_type', 'cuisine_types', 'logo', 'cover_image',
                  'phone', 'email', 'website', 'facebook', 'instagram', 'twitter', 'street', 'city',
                  'zone', 'postal_code', 'latitude', 'longitude', 'google_place_id',
                  'delivery_radius_km', 'delivery_fee', 'minimum_order', 'estimated_prep_time',
                  'opening_hours', 'is_open_now', 'accepts_orders', 'metadata')


class RestaurantOwnerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Restaurant
        fields = ('id', 'name', 'slug', 'restaurant_type', 'rating', 'review_count', 'is_open_now',
                  'accepts_orders', 'status', 'logo', 'cover_image', 'created_at')
        read_only_fields = ('id', 'slug', 'created_at')