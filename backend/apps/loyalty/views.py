from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone

from .models import LoyaltyProgram, LoyaltyPoint, LoyaltyReward
from .serializers import LoyaltyProgramSerializer, LoyaltyPointSerializer, LoyaltyRewardSerializer
from core.permissions import IsAdminOrSuperAdmin


class LoyaltyProgramViewSet(viewsets.ModelViewSet):
    serializer_class = LoyaltyProgramSerializer
    permission_classes = [IsAdminOrSuperAdmin]
    queryset = LoyaltyProgram.objects.all().order_by('-created_at')


class LoyaltyPointViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = LoyaltyPointSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        return LoyaltyPoint.objects.filter(user=user).order_by('-created_at')


class LoyaltyRewardViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = LoyaltyRewardSerializer
    permission_classes = [IsAuthenticated]
    queryset = LoyaltyReward.objects.filter(is_active=True).order_by('points_required')
