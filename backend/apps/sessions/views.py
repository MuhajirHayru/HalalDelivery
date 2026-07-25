from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from core.permissions import IsAdminOrSuperAdmin

from .models import Session
from .serializers import SessionSerializer


class SessionViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = SessionSerializer
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.request.user.role in ('SUPER_ADMIN', 'ADMIN'):
            return [IsAdminOrSuperAdmin()]
        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        if user.role in ('SUPER_ADMIN', 'ADMIN'):
            return Session.objects.all().order_by('-created_at')
        return Session.objects.filter(user=user).order_by('-created_at')
