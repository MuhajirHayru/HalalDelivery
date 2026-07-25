from rest_framework import serializers
from .models import Referral, ReferralReward


class ReferralRewardSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReferralReward
        fields = ('id', 'referral', 'user', 'reward_type', 'amount', 'currency', 'is_paid', 'paid_at', 'created_at')
        read_only_fields = ('id', 'created_at')


class ReferralSerializer(serializers.ModelSerializer):
    rewards = ReferralRewardSerializer(many=True, read_only=True)
    referrer_email = serializers.CharField(source='referrer.email', read_only=True)
    referred_email = serializers.CharField(source='referred.email', read_only=True)

    class Meta:
        model = Referral
        fields = ('id', 'referrer', 'referrer_email', 'referred', 'referred_email', 'code', 'is_used', 'used_at', 'rewards', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')


class ReferralCreateSerializer(serializers.Serializer):
    referred_email = serializers.EmailField()
    code = serializers.CharField(max_length=50)

    def create(self, validated_data):
        from django.contrib.auth import get_user_model
        User = get_user_model()
        user = self.context['request'].user
        try:
            referred_user = User.objects.get(email=validated_data['referred_email'])
        except User.DoesNotExist:
            referred_user = None
        referral = Referral.objects.create(
            referrer=user,
            referred=referred_user,
            code=validated_data['code'],
        )
        return referral

    def to_representation(self, instance):
        return ReferralSerializer(instance).data
