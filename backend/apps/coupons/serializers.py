from rest_framework import serializers
from .models import Coupon, CouponUsage


class CouponSerializer(serializers.ModelSerializer):
    is_valid = serializers.BooleanField(read_only=True)

    class Meta:
        model = Coupon
        fields = ('id', 'code', 'restaurant', 'discount_type', 'discount_value', 'min_order_amount',
                  'max_discount_amount', 'currency', 'usage_limit', 'used_count', 'is_active',
                  'valid_from', 'valid_to', 'description', 'is_valid', 'created_at', 'updated_at')
        read_only_fields = ('id', 'used_count', 'created_at', 'updated_at')


class CouponCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Coupon
        fields = ('code', 'restaurant', 'discount_type', 'discount_value', 'min_order_amount',
                  'max_discount_amount', 'currency', 'usage_limit', 'valid_from', 'valid_to', 'description')


class CouponUsageSerializer(serializers.ModelSerializer):
    coupon_code = serializers.CharField(source='coupon.code', read_only=True)

    class Meta:
        model = CouponUsage
        fields = ('id', 'coupon', 'coupon_code', 'user', 'order', 'discount_amount', 'metadata', 'created_at')
        read_only_fields = ('id', 'user', 'created_at')
