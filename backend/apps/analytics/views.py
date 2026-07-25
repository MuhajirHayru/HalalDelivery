from rest_framework import viewsets
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Sum, Count, Q
from django.utils import timezone
from datetime import timedelta

from .models import AnalyticsEvent, DailyAnalytics, RestaurantAnalytics, RiderAnalytics
from .serializers import AnalyticsEventSerializer, DailyAnalyticsSerializer, RestaurantAnalyticsSerializer, RiderAnalyticsSerializer
from core.permissions import IsAdminOrSuperAdmin
from ..users.models import User
from ..restaurants.models import Restaurant
from ..orders.models import Order
from ..riders.models import RiderProfile
from ..payments.models import PaymentTransaction
from ..users.models import User
from ..restaurants.models import Restaurant
from ..orders.models import Order
from ..riders.models import RiderProfile
from ..payments.models import PaymentTransaction


class AnalyticsEventViewSet(viewsets.ModelViewSet):
    serializer_class = AnalyticsEventSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role in ('SUPER_ADMIN', 'ADMIN'):
            return AnalyticsEvent.objects.all().order_by('-created_at')
        return AnalyticsEvent.objects.filter(user=user).order_by('-created_at')


class DailyAnalyticsViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = DailyAnalyticsSerializer
    permission_classes = [IsAdminOrSuperAdmin]
    queryset = DailyAnalytics.objects.all().order_by('-date')


class RestaurantAnalyticsViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = RestaurantAnalyticsSerializer
    permission_classes = [IsAdminOrSuperAdmin]
    queryset = RestaurantAnalytics.objects.all().order_by('-date')


class RiderAnalyticsViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = RiderAnalyticsSerializer
    permission_classes = [IsAdminOrSuperAdmin]
    queryset = RiderAnalytics.objects.all().order_by('-date')


@api_view(['GET'])
@permission_classes([IsAdminOrSuperAdmin])
def admin_dashboard_stats(request):
    now = timezone.now()
    today = now.date()
    week_start = today - timedelta(days=today.weekday())
    month_start = today.replace(day=1)

    total_users = User.objects.filter(is_deleted=False, role='CUSTOMER').count()
    total_restaurants = Restaurant.objects.filter(is_deleted=False).count()
    pending_restaurants = Restaurant.objects.filter(status='PENDING', is_deleted=False).count()
    total_orders = Order.objects.filter(is_deleted=False).count()
    today_orders = Order.objects.filter(created_at__date=today, is_deleted=False).count()
    monthly_revenue = PaymentTransaction.objects.filter(
        status='COMPLETED', created_at__date__gte=month_start
    ).aggregate(total=Sum('amount'))['total'] or 0
    total_riders = RiderProfile.objects.filter(is_verified=True).count()
    pending_verifications = User.objects.filter(role='DELIVERY_RIDER', is_verified=False, is_deleted=False).count()

    top_restaurants = Restaurant.objects.filter(
        status='APPROVED', is_deleted=False
    ).order_by('-rating')[:5].values('id', 'name', 'rating', 'review_count')

    recent_orders = Order.objects.filter(is_deleted=False).order_by('-created_at')[:10].values(
        'id', 'order_number', 'status', 'total', 'created_at', 'restaurant__name', 'customer__email'
    )

    return Response({
        'total_users': total_users,
        'total_restaurants': total_restaurants,
        'pending_restaurants': pending_restaurants,
        'total_orders': total_orders,
        'today_orders': today_orders,
        'monthly_revenue': monthly_revenue,
        'total_riders': total_riders,
        'pending_verifications': pending_verifications,
        'top_restaurants': list(top_restaurants),
        'recent_orders': list(recent_orders),
        'periods': {
            'today': str(today),
            'week_start': str(week_start),
            'month_start': str(month_start),
        },
    })