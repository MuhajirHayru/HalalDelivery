from rest_framework import serializers
from .models import LoyaltyProgram, LoyaltyPoint, LoyaltyReward


class LoyaltyProgramSerializer(serializers.ModelSerializer):
    class Meta:
        model = LoyaltyProgram
        fields = ('id', 'name', 'description', 'points_per_order', 'points_per_currency', 'point_value',
                  'min_points_to_redeem', 'is_active', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')


class LoyaltyPointSerializer(serializers.ModelSerializer):
    class Meta:
        model = LoyaltyPoint
        fields = ('id', 'user', 'program', 'points', 'transaction_type', 'reference', 'description', 'expires_at', 'created_at')
        read_only_fields = ('id', 'created_at')


class LoyaltyRewardSerializer(serializers.ModelSerializer):
    class Meta:
        model = LoyaltyReward
        fields = ('id', 'program', 'name', 'description', 'points_required', 'reward_type', 'reward_value', 'currency', 'is_active', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')
