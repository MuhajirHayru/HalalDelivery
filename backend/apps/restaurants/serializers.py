from rest_framework import serializers
from .models import Restaurant, RestaurantStaff


def normalize_cuisine_types(value):
    """Always return a list of strings regardless of stored format."""
    if isinstance(value, list):
        return [str(v) for v in value if v]
    if isinstance(value, str) and value.strip():
        return [value.strip()]
    return []


class RestaurantSerializer(serializers.ModelSerializer):
    cuisine_types = serializers.SerializerMethodField()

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

    def get_cuisine_types(self, obj):
        return normalize_cuisine_types(obj.cuisine_types)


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


class RestaurantStaffSerializer(serializers.ModelSerializer):
    user_id = serializers.IntegerField(read_only=True)
    user_name = serializers.CharField(source='user.full_name', read_only=True)
    user_email = serializers.EmailField(source='user.email', read_only=True)
    user_phone = serializers.CharField(source='user.phone', read_only=True)

    class Meta:
        model = RestaurantStaff
        fields = ('id', 'restaurant', 'user_id', 'user_name', 'user_email', 'user_phone',
                  'can_manage_menu', 'can_manage_orders', 'is_active', 'created_at')
        read_only_fields = ('id', 'restaurant', 'created_at')