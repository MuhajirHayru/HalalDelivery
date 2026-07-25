from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.utils import timezone

from .models import Referral, ReferralReward
from .serializers import ReferralSerializer, ReferralCreateSerializer, ReferralRewardSerializer


class ReferralViewSet(viewsets.ModelViewSet):
    serializer_class = ReferralSerializer
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.action == 'create':
            return ReferralCreateSerializer
        return ReferralSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role in ('SUPER_ADMIN', 'ADMIN'):
            return Referral.objects.all().order_by('-created_at')
        return Referral.objects.filter(referrer=user).order_by('-created_at')

    def perform_create(self, serializer):
        serializer.save()

    @action(detail=True, methods=['post'])
    def mark_used(self, request, pk=None):
        referral = self.get_object()
        if referral.is_used:
            return Response({'error': 'Referral already used'}, status=status.HTTP_400_BAD_REQUEST)
        referral.is_used = True
        referral.used_at = timezone.now()
        referral.save(update_fields=['is_used', 'used_at'])
        ReferralReward.objects.create(
            referral=referral,
            user=referral.referrer,
            reward_type='WALLET',
            amount=5.00,
            currency='USD',
        )
        return Response({'message': 'Referral marked as used'})


class ReferralRewardViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ReferralRewardSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role in ('SUPER_ADMIN', 'ADMIN'):
            return ReferralReward.objects.all().order_by('-created_at')
        return ReferralReward.objects.filter(user=user).order_by('-created_at')
