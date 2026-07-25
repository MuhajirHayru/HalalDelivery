from rest_framework import serializers
from .models import Review, ReviewImage, ReviewReply


class ReviewImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReviewImage
        fields = ('id', 'review', 'image', 'caption', 'sort_order', 'created_at')


class ReviewReplySerializer(serializers.ModelSerializer):
    user_email = serializers.CharField(source='user.email', read_only=True)

    class Meta:
        model = ReviewReply
        fields = ('id', 'review', 'user', 'user_email', 'comment', 'is_owner', 'created_at', 'updated_at')
        read_only_fields = ('id', 'user', 'created_at', 'updated_at')


class ReviewSerializer(serializers.ModelSerializer):
    images = ReviewImageSerializer(many=True, read_only=True)
    replies = ReviewReplySerializer(many=True, read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    restaurant_name = serializers.CharField(source='restaurant.name', read_only=True)

    class Meta:
        model = Review
        fields = ('id', 'user', 'user_email', 'restaurant', 'restaurant_name', 'order', 'rating',
                  'food_rating', 'delivery_rating', 'comment', 'is_anonymous', 'is_verified_purchase',
                  'is_hidden', 'images', 'replies', 'created_at', 'updated_at')
        read_only_fields = ('id', 'user', 'created_at', 'updated_at')


class ReviewCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = ('restaurant', 'order', 'rating', 'food_rating', 'delivery_rating', 'comment', 'is_anonymous')

    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)
