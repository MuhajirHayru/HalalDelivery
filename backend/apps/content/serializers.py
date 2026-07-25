from rest_framework import serializers
from .models import Banner, Slider, PromoBanner


class BannerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Banner
        fields = ('id', 'title', 'subtitle', 'image', 'link', 'position', 'is_active', 'sort_order', 'start_date', 'end_date', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')


class SliderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Slider
        fields = ('id', 'title', 'subtitle', 'images', 'link', 'is_active', 'sort_order', 'start_date', 'end_date', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')


class PromoBannerSerializer(serializers.ModelSerializer):
    class Meta:
        model = PromoBanner
        fields = ('id', 'title', 'subtitle', 'image', 'link', 'coupon_code', 'is_active', 'sort_order', 'start_date', 'end_date', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')
