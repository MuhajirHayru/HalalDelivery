import logging
from rest_framework import generics, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView
from django.conf import settings
from rest_framework.viewsets import ModelViewSet
from rest_framework.authtoken.models import Token

from .models import User
from .serializers import (
    CustomTokenObtainPairSerializer,
    UserSerializer,
    UserProfileSerializer,
    RegisterSerializer,
)
from .permissions import IsOwnerOrAdmin
from core.permissions import IsSuperAdmin, IsAdminOrSuperAdmin


logger = logging.getLogger(__name__)


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = []


class LoginView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer


class UserViewSet(ModelViewSet):
    queryset = User.objects.filter(is_deleted=False)
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.action in ('retrieve', 'update', 'partial_update', 'me'):
            return UserProfileSerializer
        return UserSerializer

    def get_permissions(self):
        if self.action == 'create':
            permission_classes = []
        elif self.action in ('list', 'destroy', 'update', 'partial_update'):
            permission_classes = [IsAdminOrSuperAdmin]
        elif self.action in ('me', 'update_me'):
            permission_classes = [IsAuthenticated]
        else:
            permission_classes = [IsOwnerOrAdmin]
        return [p() for p in permission_classes]

    def get_queryset(self):
        user = self.request.user
        if user.role in ('SUPER_ADMIN', 'ADMIN'):
            return User.objects.filter(is_deleted=False)
        return User.objects.filter(id=user.id, is_deleted=False)

    @action(detail=False, methods=['get', 'put', 'patch'], permission_classes=[IsAuthenticated])
    def me(self, request):
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)

    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated])
    def logout(self, request):
        try:
            request.auth.delete()
        except Exception as e:
            logger.warning('Logout token deletion failed: %s', e)
        return Response({'detail': 'Logged out successfully'}, status=status.HTTP_205_RESET_CONTENT)