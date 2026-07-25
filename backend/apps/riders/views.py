from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.conf import settings
from django.utils import timezone
from .models import RiderProfile, Vehicle, RiderLocation, RiderVerification, RiderEarning
from .serializers import VehicleSerializer, RiderProfileSerializer, RiderLocationSerializer, RiderVerificationSerializer, RiderEarningSerializer
from ..users.permissions import IsRiderPermission
from .models import RiderStatus


def get_client_ip(request):
    return request.META.get('REMOTE_ADDR', '0.0.0.0')


class VehicleViewSet(viewsets.ModelViewSet):
    serializer_class = VehicleSerializer
    permission_classes = [IsAuthenticated, IsRiderPermission]

    def get_queryset(self):
        return Vehicle.objects.filter(rider=self.request.user)


class RiderProfileViewSet(viewsets.ModelViewSet):
    serializer_class = RiderProfileSerializer
    permission_classes = [IsAuthenticated, IsRiderPermission]

    def get_queryset(self):
        return RiderProfile.objects.filter(rider=self.request.user)

    def get_object(self):
        return RiderProfile.objects.get_or_create(rider=self.request.user)[0]

    @action(detail=True, methods=['post'])
    def toggle_availability(self, request, pk=None):
        profile = self.get_object()
        profile.is_available = not profile.is_available
        profile.status = RiderStatus.AVAILABLE if profile.is_available else RiderStatus.OFFLINE
        profile.last_seen = timezone.now()
        profile.save()
        return Response({'is_available': profile.is_available})

    @action(detail=True, methods=['post'])
    def update_location(self, request, pk=None):
        RiderLocation.objects.create(
            rider=request.user,
            latitude=request.data.get('latitude'),
            longitude=request.data.get('longitude'),
            accuracy=request.data.get('accuracy'),
            heading=request.data.get('heading'),
            speed=request.data.get('speed'),
            battery=request.data.get('battery'),
            ip_address=get_client_ip(request),
        )
        return Response({'message': 'Location updated'})


class RiderLocationViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = RiderLocationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return RiderLocation.objects.filter(rider=self.request.user).order_by('-created_at')[:100]


class RiderVerificationViewSet(viewsets.ModelViewSet):
    serializer_class = RiderVerificationSerializer
    permission_classes = [IsAuthenticated, IsRiderPermission]

    def get_queryset(self):
        return RiderVerification.objects.filter(rider=self.request.user)


class RiderEarningViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = RiderEarningSerializer
    permission_classes = [IsAuthenticated, IsRiderPermission]

    def get_queryset(self):
        return RiderEarning.objects.filter(rider=self.request.user).order_by('-created_at')


from rest_framework.decorators import api_view, permission_classes
from django.db.models import Sum
from django.utils import timezone
from datetime import timedelta


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def rider_stats(request):
    from .models import RiderProfile
    profile, _ = RiderProfile.objects.get_or_create(rider=request.user)
    today = timezone.now().date()
    week_start = today - timedelta(days=today.weekday())
    month_start = today.replace(day=1)

    today_earnings = RiderEarning.objects.filter(
        rider=request.user, created_at__date=today, earning_type='DELIVERY'
    ).aggregate(total=Sum('amount'))['total'] or 0

    week_earnings = RiderEarning.objects.filter(
        rider=request.user, created_at__date__gte=week_start, earning_type='DELIVERY'
    ).aggregate(total=Sum('amount'))['total'] or 0

    month_earnings = RiderEarning.objects.filter(
        rider=request.user, created_at__date__gte=month_start, earning_type='DELIVERY'
    ).aggregate(total=Sum('amount'))['total'] or 0

    total_earnings = RiderEarning.objects.filter(
        rider=request.user, earning_type='DELIVERY'
    ).aggregate(total=Sum('amount'))['total'] or 0

    completed = Delivery.objects.filter(rider=request.user, status='DELIVERED').count()
    active = Delivery.objects.filter(rider=request.user, status__in=['ASSIGNED', 'ACCEPTED', 'PICKED_UP', 'ON_THE_WAY']).count()

    return Response({
        'today_earnings': today_earnings,
        'week_earnings': week_earnings,
        'month_earnings': month_earnings,
        'total_earnings': total_earnings,
        'completed_deliveries': completed,
        'active_deliveries': active,
        'rating': float(profile.rating),
        'total_deliveries': profile.total_deliveries,
        'is_available': profile.is_available,
    })