import logging
from rest_framework import generics, serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.tokens import RefreshToken
from django.db.models import Q

from .models import User, CustomerProfile, RestaurantOwnerProfile, RiderProfile, AdminProfile, AuditLog
from .serializers import (
    RegisterSerializer, LoginSerializer, UserSerializer, UserProfileSerializer,
    ChangePasswordSerializer, AdminUserCreateSerializer,
)
from .permissions import IsSuperAdmin, IsAdminOrSuperAdmin
from .location import is_location_stale

logger = logging.getLogger(__name__)


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(
            UserSerializer(user).data,
            status=status.HTTP_201_CREATED,
        )


class LoginView(TokenObtainPairView):
    serializer_class = LoginSerializer


class LogoutView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data.get('refresh')
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
        except Exception:
            pass
        return Response({'detail': 'Logged out successfully'}, status=status.HTTP_205_RESET_CONTENT)


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.filter(is_deleted=False)
    serializer_class = UserSerializer

    def get_permissions(self):
        if self.action == 'list':
            return [IsAdminOrSuperAdmin()]
        elif self.action == 'retrieve':
            return [IsAuthenticated()]
        elif self.action in ('update', 'partial_update'):
            return [IsAdminOrSuperAdmin()]
        elif self.action == 'destroy':
            return [IsSuperAdmin()]
        elif self.action in ('me', 'change_password', 'logout'):
            return [IsAuthenticated()]
        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        if user.role in ('SUPER_ADMIN', 'ADMIN'):
            return User.objects.filter(is_deleted=False)
        return User.objects.filter(id=user.id, is_deleted=False)

    @action(detail=False, methods=['get', 'put', 'patch'], url_path='me')
    def me(self, request):
        if request.method in ('PUT', 'PATCH'):
            serializer = UserProfileSerializer(request.user, data=request.data, partial=(request.method == 'PATCH'))
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response(serializer.data)
        serializer = UserProfileSerializer(request.user)
        return Response(serializer.data)

    @action(detail=False, methods=['post'], url_path='change-password')
    def change_password(self, request):
        serializer = ChangePasswordSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        request.user.set_password(serializer.validated_data['new_password'])
        request.user.must_change_password = False
        request.user.save()
        return Response({'detail': 'Password changed successfully'})

    @action(detail=False, methods=['post'], url_path='logout')
    def logout(self, request):
        try:
            refresh_token = request.data.get('refresh')
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
        except Exception:
            pass
        return Response({'detail': 'Logged out successfully'}, status=status.HTTP_205_RESET_CONTENT)


class AdminUserViewSet(viewsets.ModelViewSet):
    serializer_class = UserSerializer

    def get_permissions(self):
        if self.action in ('list', 'riders'):
            return [IsAdminOrSuperAdmin()]
        if self.action in ('create_admin', 'approve', 'reject'):
            # Only super admins approve or reject customer/driver registrations.
            return [IsSuperAdmin()]
        return [IsAdminOrSuperAdmin()]

    def get_queryset(self):
        qs = User.objects.filter(is_deleted=False)
        params = self.request.query_params
        if params.get('role'):
            qs = qs.filter(role=params['role'])
        if params.get('status'):
            qs = qs.filter(status=params['status'])
        if params.get('search'):
            search = params['search']
            qs = qs.filter(Q(email__icontains=search) | Q(full_name__icontains=search) | Q(phone__icontains=search))
        return qs

    def get_serializer_class(self):
        if self.action == 'create':
            return AdminUserCreateSerializer
        return UserSerializer

    def _guard_target(self, target):
        """Platform admins cannot manage SUPER_ADMIN accounts or themselves."""
        actor = self.request.user
        if actor.is_superuser or actor.role == 'SUPER_ADMIN':
            return
        if target.role == 'SUPER_ADMIN' or target.pk == actor.pk:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied('You cannot perform this action on this account')

    def perform_create(self, serializer):
        actor = self.request.user
        role = serializer.validated_data.get('role', 'CUSTOMER')
        if actor.role != 'SUPER_ADMIN' and role in ('SUPER_ADMIN', 'ADMIN'):
            raise serializers.ValidationError({'role': 'Only super admins can create admin accounts'})
        user = serializer.save()
        if role == 'ADMIN':
            AdminProfile.objects.get_or_create(user=user)
        elif role == 'CUSTOMER':
            CustomerProfile.objects.get_or_create(user=user)
        elif role == 'DELIVERY_RIDER':
            RiderProfile.objects.get_or_create(user=user)
        elif role == 'RESTAURANT_OWNER':
            RestaurantOwnerProfile.objects.get_or_create(user=user)
        AuditLog.record(actor, 'CREATE', 'User', user.id, {'role': role}, self.request)

    @action(detail=False, methods=['post'], url_path='create-admin', permission_classes=[IsSuperAdmin])
    def create_admin(self, request):
        """Only super admin can create admin accounts"""
        serializer = AdminUserCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save(role='ADMIN')
        AdminProfile.objects.get_or_create(user=user)
        AuditLog.record(request.user, 'CREATE', 'User', user.id, {'role': 'ADMIN'}, request)
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['post'], url_path='create-user')
    def create_staff(self, request):
        """Admin+ can create restaurant owners, riders, customers"""
        data = request.data.copy()
        role = data.get('role', 'CUSTOMER')
        if role not in ('RESTAURANT_OWNER', 'DELIVERY_RIDER', 'CUSTOMER'):
            return Response({'detail': 'Invalid role for creation'}, status=status.HTTP_400_BAD_REQUEST)

        serializer = AdminUserCreateSerializer(data=data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save(role=role)

        if role == 'CUSTOMER':
            CustomerProfile.objects.get_or_create(user=user)
        elif role == 'DELIVERY_RIDER':
            RiderProfile.objects.get_or_create(user=user)
        elif role == 'RESTAURANT_OWNER':
            RestaurantOwnerProfile.objects.get_or_create(user=user, defaults={'business_name': data.get('business_name', '')})

        AuditLog.record(request.user, 'CREATE', 'User', user.id, {'role': role}, request)
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'])
    def suspend(self, request, pk=None):
        user = self.get_object()
        self._guard_target(user)
        user.status = 'SUSPENDED'
        user.is_active = False
        user.save()
        AuditLog.record(request.user, 'SUSPEND', 'User', user.id, {'status': 'SUSPENDED'}, request)
        return Response({'detail': f'{user.email} suspended'})

    @action(detail=True, methods=['post'])
    def activate(self, request, pk=None):
        user = self.get_object()
        self._guard_target(user)
        if user.status == 'PENDING':
            return Response(
                {'detail': 'This account is waiting for approval. Use the approve or reject action.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user.status = 'ACTIVE'
        user.is_active = True
        user.save()
        AuditLog.record(request.user, 'STATUS_CHANGE', 'User', user.id, {'status': 'ACTIVE'}, request)
        return Response({'detail': f'{user.email} activated'})

    @action(detail=True, methods=['post'], url_path='approve', permission_classes=[IsSuperAdmin])
    def approve(self, request, pk=None):
        """Approve a customer or driver who registered and is waiting for review."""
        user = self.get_object()
        self._guard_target(user)
        user.status = 'ACTIVE'
        user.is_active = True
        user.is_verified = True
        user.email_verified = True
        user.save()
        profile = getattr(user, 'rider_profile', None)
        if profile is not None:
            # Only verified riders are offered deliveries.
            profile.is_verified = True
            profile.save(update_fields=['is_verified', 'updated_at'])
        AuditLog.record(request.user, 'APPROVE', 'User', user.id, {'role': user.role}, request)
        return Response(UserSerializer(user).data)

    @action(detail=True, methods=['post'], url_path='reject', permission_classes=[IsSuperAdmin])
    def reject(self, request, pk=None):
        """Reject a customer or driver who registered; optional ``reason`` is kept in the audit log."""
        user = self.get_object()
        self._guard_target(user)
        reason = str(request.data.get('reason') or '').strip()
        user.status = 'REJECTED'
        user.is_active = False
        user.is_verified = False
        user.save()
        profile = getattr(user, 'rider_profile', None)
        if profile is not None:
            profile.is_verified = False
            profile.is_available = False
            profile.status = 'offline'
            profile.save(update_fields=['is_verified', 'is_available', 'status', 'updated_at'])
        AuditLog.record(request.user, 'REJECT', 'User', user.id, {'role': user.role, 'reason': reason}, request)
        return Response(UserSerializer(user).data)

    @action(detail=True, methods=['post'])
    def ban(self, request, pk=None):
        user = self.get_object()
        self._guard_target(user)
        user.status = 'BANNED'
        user.is_active = False
        user.save()
        AuditLog.record(request.user, 'STATUS_CHANGE', 'User', user.id, {'status': 'BANNED'}, request)
        return Response({'detail': f'{user.email} banned'})

    @action(detail=True, methods=['post'], url_path='change_role', permission_classes=[IsSuperAdmin])
    def change_role(self, request, pk=None):
        user = self.get_object()
        new_role = request.data.get('role')
        if new_role not in dict(User.ROLE_CHOICES):
            return Response({'detail': 'Invalid role'}, status=status.HTTP_400_BAD_REQUEST)
        old_role = user.role
        user.role = new_role
        user.save()
        AuditLog.record(request.user, 'ROLE_CHANGE', 'User', user.id, {'from': old_role, 'to': new_role}, request)
        return Response({'detail': f'{user.email} role changed to {new_role}'})

    @action(detail=True, methods=['post'], url_path='verify')
    def verify_user(self, request, pk=None):
        user = self.get_object()
        self._guard_target(user)
        user.is_verified = True
        user.email_verified = True
        user.save()
        AuditLog.record(request.user, 'UPDATE', 'User', user.id, {'is_verified': True}, request)
        return Response({'detail': f'{user.email} verified'})

    @action(detail=True, methods=['post'], url_path='reset-password', permission_classes=[IsSuperAdmin])
    def reset_password(self, request, pk=None):
        """Super admin can reset any user's password"""
        user = self.get_object()
        new_password = request.data.get('new_password', '')
        if len(new_password) < 8:
            return Response({'detail': 'Password must be at least 8 characters'}, status=status.HTTP_400_BAD_REQUEST)
        user.set_password(new_password)
        user.must_change_password = True
        user.save()
        AuditLog.record(request.user, 'UPDATE', 'User', user.id, {'password_reset': True}, request)
        return Response({'detail': f'Password reset for {user.email}'})

    @action(detail=False, methods=['get'], url_path='riders')
    def riders(self, request):
        """List all delivery riders with profile data"""
        riders = User.objects.filter(is_deleted=False, role='DELIVERY_RIDER').select_related('rider_profile')
        data = []
        for u in riders:
            profile = getattr(u, 'rider_profile', None)
            data.append({
                'id': u.id,
                'email': u.email,
                'phone': str(u.phone or ''),
                'full_name': u.full_name,
                'status': u.status,
                'is_verified': u.is_verified,
                'created_at': u.created_at,
                'vehicle_type': getattr(profile, 'vehicle_type', '') or '',
                'license_number': getattr(profile, 'license_number', '') or '',
                'rider_status': getattr(profile, 'status', 'offline') or 'offline',
                'is_available': getattr(profile, 'is_available', False) or False,
                'current_location': (
                    getattr(profile, 'current_location', {}) or {}
                    if getattr(profile, 'status', 'offline') in ('online', 'on_delivery')
                    else {}
                ),
                'last_location_updated_at': getattr(profile, 'last_location_updated_at', None),
                'location_is_stale': is_location_stale(
                    getattr(profile, 'last_location_updated_at', None)
                ),
                'total_deliveries': getattr(profile, 'total_deliveries', 0) or 0,
                'rating_avg': float(getattr(profile, 'rating_avg', 0) or 0),
                'rating_count': getattr(profile, 'rating_count', 0) or 0,
            })
        return Response(data)

    @action(detail=False, methods=['get'])
    def stats(self, request):
        from django.db.models import Count
        stats = User.objects.filter(is_deleted=False).aggregate(
            total=Count('id'),
            customers=Count('id', filter=Q(role='CUSTOMER')),
            riders=Count('id', filter=Q(role='DELIVERY_RIDER')),
            restaurant_owners=Count('id', filter=Q(role='RESTAURANT_OWNER')),
            admins=Count('id', filter=Q(role__in=['ADMIN', 'SUPER_ADMIN'])),
        active=Count('id', filter=Q(status='ACTIVE')),
        suspended=Count('id', filter=Q(status='SUSPENDED')),
        pending=Count('id', filter=Q(status='PENDING')),
        rejected=Count('id', filter=Q(status='REJECTED')),
    )
        return Response(stats)
